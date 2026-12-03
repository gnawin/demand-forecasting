# %%
import holidays
import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from hand.data import load_nl
from hand.metric import cold_spell_bias, nrmse, nrmse_cold10, nrmse_heat, peak_week_bias

COLS = ["h_temp", "h_T1", "h_T7", "wind_h", "ghi_wm2", "weekend", "holiday"]
ALL_YEARS = range(2015, 2026)


# %% Prepare data: lags, features, target
def build_table():
    m = load_nl()

    m = m.sort_values("GASDAY")
    m = m.reset_index(drop=True)

    m["T1"] = m["temp_c"].shift(1)
    m["T7"] = m["temp_c"].rolling(7).mean()
    m = m.dropna(subset=["T7"])

    m["h_temp"] = np.maximum(0, 15.5 - m["temp_c"])
    m["h_T1"] = np.maximum(0, 15.5 - m["T1"])
    m["h_T7"] = np.maximum(0, 15.5 - m["T7"])
    m["wind_h"] = m["wind_ms"] * m["h_temp"]
    m["weekend"] = (m["GASDAY"].dt.dayofweek >= 5).astype(int)

    nl_holidays = holidays.NL(years=ALL_YEARS)
    m["holiday"] = m["GASDAY"].dt.date.isin(list(nl_holidays.keys())).astype(int)

    annual_mean = m.groupby("year")["value"].transform("mean")
    m["y"] = m["value"] / annual_mean

    return m


# %% Predict one year
def rescale(df):
    df = df.copy()
    coef = df["value"].sum() / df["pred"].sum()
    df["pred"] = coef * df["pred"]
    return df


def predict_year(m, year, cols, train_years):
    train = m[m["year"].isin(train_years)]
    test = m[m["year"] == year]

    model = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 2, 12)))
    model.fit(train[cols], train["y"])
    raw = model.predict(test[cols])

    raw = np.clip(raw, 0.001, None)

    test["pred"] = raw
    test = rescale(test)

    return test


# %% Two ways of choosing the training years
def loyo_years(year):
    return [y for y in ALL_YEARS if y != year]


def forward_years(year):
    return [y for y in ALL_YEARS if y < year]


# %% Predict a set of years one by one and compute the metrics
def evaluate(m, years, pick_train_years, cols):
    cold10 = m["temp_c"].quantile(0.10)

    rows = {}
    for year in years:
        test = predict_year(m, year, cols, pick_train_years(year))
        rows[year] = {
            "nrmse_all": nrmse(test["value"], test["pred"]),
            "nrmse_heat": nrmse_heat(test),
            "nrmse_cold10": nrmse_cold10(test, cold10),
            "peak_week": peak_week_bias(test),
            "cold_spell_2018": cold_spell_bias(test, "2018-02-24", "2018-03-04"),
            "cold_spell_2021": cold_spell_bias(test, "2021-02-07", "2021-02-14"),
        }

    return pd.DataFrame(rows).T


# %% Run
m = build_table()

# %% Leave-one-year-out, 2015-2025
loyo = evaluate(m, range(2015, 2026), loyo_years, COLS)
print(loyo)
print(loyo.mean())

# %% Forward-only, 2018-2023
fwd = evaluate(m, range(2018, 2024), forward_years, COLS)
print(fwd)
print(fwd.mean())


# %% Leakage check: shuffle the 2018 demand within the year; predictions must not change
def shuffle_test(m, year, cols):
    before = predict_year(m, year, cols, loyo_years(year))

    m2 = m.copy()
    mask = m2["year"] == year
    m2.loc[mask, "value"] = np.random.permutation(m2.loc[mask, "value"].to_numpy())
    after = predict_year(m2, year, cols, loyo_years(year))

    max_diff = (before["pred"] - after["pred"]).abs().max()
    shuffled_nrmse = nrmse(after["value"], after["pred"])
    return max_diff, shuffled_nrmse


shuffle_test(m, 2018, COLS)
