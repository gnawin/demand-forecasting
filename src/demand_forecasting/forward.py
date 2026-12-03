"""Forward-only reconstruction, with measured annual totals supplied as before."""

from pathlib import Path

import pandas as pd

from .reconstructions import comparison_frame, reconstruct
from .work_metrics import score_year, summarize
from .work_outputs import record_result


def forward_years(years: list[int], heldout: int, count: int | None = None) -> list[int]:
    selected = [year for year in sorted(years) if 2015 <= year < heldout]
    if count is not None:
        required = list(range(heldout - count, heldout))
        if not set(required) <= set(selected):
            raise ValueError(f"Missing required previous years: {required}.")
        selected = required
    if not selected:
        raise ValueError("Forward-only training requires an earlier year.")
    return selected


def forward_wins(by_year: pd.DataFrame) -> pd.DataFrame:
    pivot = by_year.pivot(index="year", columns="method", values="nrmse_all")
    if pivot.isna().any().any():
        raise ValueError("Forward comparisons require paired years.")
    return pd.DataFrame(
        [
            {"method": name, "years_better_than_R3": int((pivot[name] < pivot["R3"]).sum()), "years": len(pivot)}
            for name in pivot.columns
            if name != "R3"
        ]
    )


def run_forward(base: Path) -> None:
    frame, _, settings = comparison_frame(base)
    years = list(range(2018, 2024))
    evaluation = frame.loc[frame["year"].isin(years)].dropna(subset=["GXX"])
    threshold = float(evaluation["temp_c"].quantile(0.1))
    rows, predictions = [], []
    for year in years:
        test = evaluation.loc[evaluation["year"] == year]
        inputs = test.drop(columns=["value", "rest"])
        annual = float(test["value"].sum())
        predicted = pd.DataFrame(index=test.index)
        for label, count in [("all", None), ("3", 3), ("1", 1)]:
            selected = forward_years(list(frame["year"].unique()), year, count)
            train = frame.loc[frame["year"].isin(selected)]
            methods = ["R3", "R4", "R5"] if count is None else ["R5"]
            rebuilt = reconstruct(train, inputs, annual, methods)
            for method in methods:
                name = method if method == "R3" else f"{method}_{label}"
                predicted[name] = rebuilt[method]
                rows.append(
                    {
                        "method": name,
                        "training_years": "" if method == "R3" else ",".join(map(str, selected)),
                        **score_year(test, rebuilt[method], threshold, settings["cold_spells"]),
                    }
                )
        predictions.append(predicted.assign(measured=test["value"], year=year))
    by_year = pd.DataFrame(rows)
    pd.concat(predictions).to_parquet(base / "results" / "work_package" / "forward_2018-2023.parquet")
    record_result(
        base,
        9,
        "Forward-only test (3)",
        "Setup: R3 is unchanged and all-official; R5_all and R4_all train on every earlier year from 2015. "
        "R5_3 and R5_1 train on exactly the three and one calendar years immediately before the held-out year. "
        "Window/validation: 2018-2023, strictly forward-only, all six GXX years available. "
        "All variants are rescaled to the same measured annual total on common daily support. "
        "Cold10 threshold is computed over the evaluated 2018-2023 temperatures. "
        "Metrics are fractions; per-year training membership is retained. "
        "Win counts use strict lower nrmse_all than R3, without rounding.",
        {"summary": summarize(by_year, ["method"]), "by_year": by_year, "wins": forward_wins(by_year)},
    )


if __name__ == "__main__":
    run_forward(Path.cwd())
