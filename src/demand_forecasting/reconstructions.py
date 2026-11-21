"""R1-R5 comparisons without modifying the existing heat baseline."""

from pathlib import Path

import pandas as pd

from .gxx import gxx_daily
from .learned import daily_lags, linear_prediction
from .rescale import to_annual_total
from .scope import load_inputs, profile_scope
from .work_metrics import score_year, summarize
from .work_outputs import record_result


def reconstruct(train: pd.DataFrame, inputs: pd.DataFrame, annual_total: float, methods: list[str]) -> pd.DataFrame:
    if "value" in inputs:
        raise ValueError("Held-out inputs must not contain daily demand.")
    predictions = {}
    profile = inputs["profile_part"]
    rest_total = annual_total - profile.sum()
    if rest_total <= 0:
        raise ValueError("Official profile volume exhausts measured annual DIS on common support.")
    for name in methods:
        if name == "R1":
            prediction = inputs["NEDU"]
        elif name == "R2":
            prediction = profile + rest_total / len(inputs)
        elif name == "R3":
            prediction = profile + to_annual_total(inputs["GXX"], rest_total)
        elif name == "R4":
            rest_train = train.assign(value=train["rest"])
            prediction = profile + to_annual_total(linear_prediction(rest_train, inputs), rest_total)
        elif name == "R5":
            prediction = linear_prediction(train, inputs)
        else:
            raise ValueError(f"Unknown reconstruction {name}.")
        predictions[name] = to_annual_total(prediction, annual_total)
    return pd.DataFrame(predictions)


def comparison_frame(base: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    daily, _, settings = load_inputs(base)
    gxx, _ = gxx_daily(base, settings)
    daily["GXX"] = gxx.reindex(daily.index)
    frame = daily_lags(daily).dropna(subset=["value", "G1A", "G2A", "NEDU"])
    volumes = pd.read_csv(base / "data" / "reference" / "nedu_annual_volumes.csv")
    frame, _ = profile_scope(frame, volumes)
    return frame, volumes, settings


def compare_window(
    frame: pd.DataFrame, years: list[int], methods: list[str], spells: list[dict]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = frame.loc[frame["year"].isin(years)].copy()
    if "R3" in methods:
        data = data.dropna(subset=["GXX"])
    threshold = float(data["temp_c"].quantile(0.1))
    rows, predictions = [], []
    for year in years:
        train = data.loc[data["year"] != year]
        test = data.loc[data["year"] == year]
        inputs = test.drop(columns=["value", "rest"])
        predicted = reconstruct(train, inputs, float(test["value"].sum()), methods)
        predictions.append(predicted.assign(measured=test["value"], year=year))
        for name in methods:
            rows.append({"method": name, **score_year(test, predicted[name], threshold, spells)})
    return pd.DataFrame(rows), pd.concat(predictions)


def run_reconstructions(base: Path) -> None:
    frame, _, settings = comparison_frame(base)
    results, summaries = [], []
    for first, methods in [
        (2016, ["R1", "R2", "R3", "R4", "R5"]),
        (2020, ["R1", "R2", "R3", "R4", "R5"]),
        (2015, ["R1", "R2", "R4", "R5"]),
    ]:
        by_year, predictions = compare_window(frame, list(range(first, 2024)), methods, settings["cold_spells"])
        by_year.insert(0, "window", f"{first}-2023")
        results.append(by_year)
        summaries.append(summarize(by_year, ["window", "method"]))
        output = base / "results" / "work_package"
        output.mkdir(parents=True, exist_ok=True)
        predictions.to_parquet(output / f"reconstructions_{first}-2023.parquet")
    record_result(
        base,
        6,
        "Five DIS reconstructions (1.5)",
        "Setup: fixed official-volume R1/R2/R3, LIN2 on rest (R4), LIN2 on DIS (R5). "
        "Validation: leave one calendar year out within each reported window; all other years in that window train the learner. "
        "All methods in a window use the same days and measured annual total. "
        "Weather lags are continuous across years; the first six days of 2015 lack full lags and are dropped. "
        "Official category volumes are distributed over the common-support gas days before constructing rest. "
        "Cold10 threshold uses all common-support temperatures in the reported window, not a separate threshold per year. "
        "All errors below are fractions, not percentages. No settings were adjusted to match exploratory references.",
        {"summary": pd.concat(summaries, ignore_index=True), "by_year": pd.concat(results, ignore_index=True)},
    )


if __name__ == "__main__":
    run_reconstructions(Path.cwd())
