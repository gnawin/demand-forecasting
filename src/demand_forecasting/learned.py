"""Frozen weather-only daily features and training-year-only estimators."""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits


def daily_lags(daily: pd.DataFrame) -> pd.DataFrame:
    dates = daily.index.tz_convert("Europe/Amsterdam").tz_localize(None).normalize()
    if not dates.equals(pd.date_range(dates[0], dates[-1], freq="D")):
        raise ValueError("Compute weather lags on a continuous daily frame before selecting years.")
    frame = daily.copy()
    for days in (1, 2, 3):
        frame[f"T{days}"] = frame["temp_c"].shift(days)
    frame["T7"] = frame["temp_c"].rolling(7, min_periods=7).mean()
    frame["day_of_week"] = frame["weekday"]
    return frame.dropna(subset=["temp_c", "T1", "T2", "T3", "T7", "wind_ms", "ghi_wm2", "tac"])


def linear_features(frame: pd.DataFrame, enhanced: bool = True) -> pd.DataFrame:
    h = {name: np.maximum(0, 15.5 - frame[name]) for name in ("temp_c", "T1", "T2", "T3", "T7", "tac")}
    features = {f"h_{name}": values for name, values in h.items()}
    heat, lag = h["temp_c"], h["T7"]
    features.update(
        {
            "wind": frame["wind_ms"],
            "wind_heat": frame["wind_ms"] * heat,
            "ghi": frame["ghi_wm2"],
            "ghi_heating": frame["ghi_wm2"] * (heat > 0),
            "weekend": frame["weekend"],
            "weekend_heat": frame["weekend"] * heat,
            "holiday": frame["holiday"],
        }
    )
    for month in range(2, 13):
        features[f"month_{month}"] = (frame["month"] == month).astype(float)
    if enhanced:
        features.update(
            {
                "heat_squared": heat**2,
                "lag_squared": lag**2,
                "wind_squared_heat": frame["wind_ms"] ** 2 * heat,
                "heat_lag": heat * lag,
                "ghi_heat": frame["ghi_wm2"] * heat,
            }
        )
        for month in range(2, 13):
            features[f"month_{month}_heat"] = features[f"month_{month}"] * heat
        for day in range(1, 7):
            features[f"weekday_{day}"] = (frame["day_of_week"] == day).astype(float)
        for k in (1, 2, 3):
            angle = 2 * np.pi * k * frame["day_of_year"] / 365.25
            features[f"sin_{k}"] = np.sin(angle)
            features[f"cos_{k}"] = np.cos(angle)
    return pd.DataFrame(features, index=frame.index)


def normalized_target(train: pd.DataFrame) -> pd.Series:
    means = train.groupby("year")["value"].transform("mean")
    if not np.isfinite(train["value"]).all() or not np.isfinite(means).all() or (means <= 0).any():
        raise ValueError("Training targets must be finite with positive annual means.")
    return train["value"] / means


def linear_prediction(train: pd.DataFrame, inputs: pd.DataFrame, enhanced: bool = True) -> pd.Series:
    if set(train["year"]) & set(inputs["year"]):
        raise ValueError("Training and prediction years must be disjoint.")
    with threadpool_limits(limits=2):
        model = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 2, 12)))
        model.fit(linear_features(train, enhanced), normalized_target(train))
        values = model.predict(linear_features(inputs, enhanced))
    return pd.Series(np.maximum(values, 1e-3), index=inputs.index)


TREE_FEATURES = ["temp_c", "T1", "T2", "T3", "T7", "wind_ms", "ghi_wm2", "tac", "day_of_week", "day_of_year"]


def model_prediction(train: pd.DataFrame, inputs: pd.DataFrame, method: str) -> pd.Series:
    if "value" in inputs or set(train["year"]) & set(inputs["year"]):
        raise ValueError("Predict using demand-free inputs from held-out years only.")
    if method in {"LIN1", "LIN2"}:
        return linear_prediction(train, inputs, enhanced=method == "LIN2")
    if method not in {"TREE", "HYB"}:
        raise ValueError(f"Unknown frozen model {method}.")
    xtrain, xtest = train[TREE_FEATURES].copy(), inputs[TREE_FEATURES].copy()
    target = normalized_target(train)
    if method == "HYB":
        if train["year"].nunique() < 2:
            raise ValueError("HYB requires at least two training years for inner LOYO.")
        oof = pd.Series(index=train.index, dtype=float)
        for year in sorted(train["year"].unique()):
            inner_train = train.loc[train["year"] != year]
            inner_test = train.loc[train["year"] == year].drop(columns="value")
            oof.loc[inner_test.index] = linear_prediction(inner_train, inner_test)
        xtrain["base"] = oof
        xtest["base"] = linear_prediction(train, inputs)
        target = target / oof - 1
    with threadpool_limits(limits=2):
        model = HistGradientBoostingRegressor(random_state=0, max_iter=300, learning_rate=0.05, max_depth=4)
        model.fit(xtrain, target)
        prediction = pd.Series(model.predict(xtest), index=inputs.index)
    if method == "HYB":
        prediction = xtest["base"] * (1 + prediction)
    return prediction
