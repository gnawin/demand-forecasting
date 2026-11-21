"""Add the frozen reports in spec-2 without changing existing methods or tables."""

import argparse
import hashlib
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .forward import forward_years
from .gates import replace_report_section
from .learned import daily_lags, linear_features, linear_prediction, normalized_target
from .rescale import to_annual_total
from .scope import load_inputs
from .work_metrics import score_year, summarize
from .work_outputs import markdown_table, record_result

LOG = logging.getLogger(__name__)
GROUPS = {
    "G1": ["heat_squared", "lag_squared", "heat_lag"],
    "G2": [f"weekday_{day}" for day in range(1, 7)],
    "G3": [f"{function}_{k}" for k in (1, 2, 3) for function in ("sin", "cos")],
    "G4": ["wind_squared_heat", "ghi_heat"],
    "G5": [f"month_{month}_heat" for month in range(2, 13)],
}
LADDER = ["LIN0", "M0", "M1", "M2", "M3", "M4", "M5"]
DROP_ONE = [f"LIN2_without_{group}" for group in GROUPS]
TRAINING_LENGTHS = [("all_earlier_years", None), ("3_years_before", 3), ("1_year_before", 1)]
SUMMARY_METRICS = [
    "nrmse_all",
    "nrmse_heat",
    "nrmse_cold10",
    "peak_week",
    "cold_spell_2018",
    "cold_spell_2021",
    "peak_week_mean_absolute",
    "peak_week_min",
    "peak_week_max",
]


def ablation_features(frame: pd.DataFrame, variant: str) -> pd.DataFrame:
    full = linear_features(frame)
    basic = list(linear_features(frame, enhanced=False).columns)
    if variant == "LIN0":
        selected = {"h_temp_c", "h_T1", "h_T7", "wind_heat", "ghi", "weekend", "holiday"}
    elif variant in LADDER:
        selected = set(basic)
        for group in list(GROUPS)[: int(variant[1:])]:
            selected.update(GROUPS[group])
    elif variant in DROP_ONE:
        selected = set(full.columns) - set(GROUPS[variant.removeprefix("LIN2_without_")])
    else:
        raise ValueError(f"Unspecified ablation variant: {variant}.")
    return full.loc[:, [name for name in full if name in selected]]


def ablation_prediction(train: pd.DataFrame, inputs: pd.DataFrame, variant: str) -> pd.Series:
    if "value" in inputs or set(train["year"]) & set(inputs["year"]):
        raise ValueError("Ablations require demand-free held-out inputs and disjoint training years.")
    with threadpool_limits(limits=2):
        estimator = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 2, 12)))
        estimator.fit(ablation_features(train, variant), normalized_target(train))
        values = estimator.predict(ablation_features(inputs, variant))
    return pd.Series(np.maximum(values, 1e-3), index=inputs.index)


def ladder_selection(summary: pd.DataFrame) -> pd.DataFrame:
    ladder = summary.set_index("variant").loc[LADDER]
    reference = ladder.loc["M5"]
    eligible = ladder.loc[
        (ladder["nrmse_all"] <= reference["nrmse_all"] + 0.003)
        & (ladder["nrmse_cold10"] <= reference["nrmse_cold10"] + 0.003)
    ]
    if eligible.empty:
        raise ValueError("No ladder candidate, including M5, satisfies the specified rule.")
    name = eligible["features"].idxmin()
    return pd.DataFrame(
        [
            {
                "ladder_candidate": name,
                "features": int(eligible.loc[name, "features"]),
                "nrmse_all": eligible.loc[name, "nrmse_all"],
                "nrmse_all_limit": reference["nrmse_all"] + 0.003,
                "nrmse_cold10": eligible.loc[name, "nrmse_cold10"],
                "nrmse_cold10_limit": reference["nrmse_cold10"] + 0.003,
            }
        ]
    )


def group_contributions(summary: pd.DataFrame) -> pd.DataFrame:
    scores = summary.set_index("variant")
    rows = []
    for step, group in enumerate(GROUPS, 1):
        row = {"group": group}
        for metric in SUMMARY_METRICS:
            row[f"ladder_{metric}_pp"] = 100 * (scores.loc[f"M{step}", metric] - scores.loc[f"M{step - 1}", metric])
            row[f"drop_one_{metric}_pp"] = 100 * (
                scores.loc[f"LIN2_without_{group}", metric] - scores.loc["M5", metric]
            )
        rows.append(row)
    return pd.DataFrame(rows)


def forward_table(by_year: pd.DataFrame, variants: list[str], reference: pd.DataFrame) -> pd.DataFrame:
    rows = []
    selected = by_year.loc[by_year["variant"].isin(variants)]
    for (variant, training), group in selected.groupby(["variant", "training"], sort=False):
        row = {"variant": variant, "features": int(group["features"].iloc[0]), "training": training}
        for year in range(2018, 2024):
            values = group.loc[group["year"] == year].iloc[0]
            for metric in ("nrmse_all", "peak_week"):
                row[f"{metric}_{year}"] = values[metric]
        for metric in ("nrmse_all", "peak_week"):
            row[f"{metric}_mean"] = group[metric].mean()
        rows.append(row)
    row = {"variant": "R3", "features": np.nan, "training": "official"}
    for year in range(2018, 2024):
        values = reference.loc[reference["year"] == year].iloc[0]
        for metric in ("nrmse_all", "peak_week"):
            row[f"{metric}_{year}"] = values[metric]
    for metric in ("nrmse_all", "peak_week"):
        row[f"{metric}_mean"] = reference[metric].mean()
    return pd.DataFrame([*rows, row])


def update_report(base: Path, title: str, text: str, tables: dict[str, pd.DataFrame]) -> None:
    report = base / "docs" / "overnight_report_2.md"
    body = text
    for name, table in tables.items():
        body += f"\n\n### {name}\n\n{markdown_table(table)}"
    report.write_text(
        replace_report_section(report.read_text(encoding="utf-8"), title, body), encoding="utf-8", newline="\n"
    )


def run_ablation(base: Path) -> None:
    daily, _, settings = load_inputs(base)
    data = daily_lags(daily).dropna(subset=["value"])
    years = list(range(2015, 2026))
    threshold = float(data["temp_c"].quantile(0.1))
    forward_threshold = float(data.loc[data["year"].between(2018, 2023), "temp_c"].quantile(0.1))
    reference = pd.read_csv(base / "docs" / "tables" / "result-9" / "by_year.csv")
    r3 = reference.loc[reference["method"] == "R3"]
    loyo, forward, identity = [], [], []
    for variant in [*LADDER, *DROP_ONE]:
        LOG.info("5.1 variant %s", variant)
        features = len(ablation_features(data, variant).columns)
        for year in years:
            train, test = data.loc[data["year"] != year], data.loc[data["year"] == year]
            inputs = test.drop(columns="value")
            raw = ablation_prediction(train, inputs, variant)
            predicted = to_annual_total(raw, test["value"].sum())
            if variant == "M5":
                expected = to_annual_total(linear_prediction(train, inputs), test["value"].sum())
                np.testing.assert_allclose(predicted, expected, atol=1e-9, rtol=0)
                identity.append(
                    {"protocol": "loyo", "year": year, "max_abs_difference": (predicted - expected).abs().max()}
                )
            loyo.append(
                {
                    "variant": variant,
                    "features": features,
                    "training_years": ",".join(map(str, sorted(train["year"].unique()))),
                    **score_year(test, predicted, threshold, settings["cold_spells"]),
                }
            )
        for training, count in TRAINING_LENGTHS:
            for year in range(2018, 2024):
                selected = forward_years(years, year, count)
                train, test = data.loc[data["year"].isin(selected)], data.loc[data["year"] == year]
                inputs = test.drop(columns="value")
                if len(test) != int(r3.loc[r3["year"] == year, "days"].iloc[0]):
                    raise ValueError("Ablation and existing R3 daily support differ.")
                predicted = to_annual_total(ablation_prediction(train, inputs, variant), test["value"].sum())
                if variant == "M5":
                    expected = to_annual_total(linear_prediction(train, inputs), test["value"].sum())
                    np.testing.assert_allclose(predicted, expected, atol=1e-9, rtol=0)
                    identity.append(
                        {"protocol": training, "year": year, "max_abs_difference": (predicted - expected).abs().max()}
                    )
                metrics = score_year(test, predicted, forward_threshold, settings["cold_spells"])
                forward.append(
                    {
                        "variant": variant,
                        "features": features,
                        "training": training,
                        "year": year,
                        "training_years": ",".join(map(str, selected)),
                        "days": len(test),
                        "nrmse_all": metrics["nrmse_all"],
                        "peak_week": metrics["peak_week"],
                    }
                )
    by_year = pd.DataFrame(loyo)
    forward_by_year = pd.DataFrame(forward)
    summary = summarize(by_year, ["variant", "features"])
    selection = ladder_selection(summary)
    tables = {
        "ladder_loyo": summary.loc[summary["variant"].isin(LADDER)],
        "ladder_forward": forward_table(forward_by_year, LADDER, r3),
        "drop_one_loyo": summary.loc[summary["variant"].isin(DROP_ONE)],
        "drop_one_forward": forward_table(forward_by_year, DROP_ONE, r3),
        "ladder_candidate": selection,
        "group_contributions": group_contributions(summary),
        "loyo_by_year": by_year,
        "forward_by_year": forward_by_year,
        "m5_identity": pd.DataFrame(identity),
    }
    setup = (
        "Setup: exactly LIN0, M0-M5, then LIN2 without G1-G5, in that order; feature definitions in spec-2 section 5.1. "
        "StandardScaler then RidgeCV(logspace(-3,2,12)), trained on training years only; clip at 1e-3 and rescale "
        "to the held-out measured annual total on common support. "
        "(a) DIS, 2015-2025 leave-one-year-out. (b) 2018-2023 forward-only, all earlier years from 2015, "
        "then three prior years, then one prior year. R3 rows are copied from existing Result 9. "
        "The first six 2015 days have no full weather lags. Errors are fractions, except group deltas in percentage points. "
        "Group deltas: ladder = M_i minus M_(i-1); drop-one = LIN2_without_Gi minus M5, for each reported metric. "
        "ladder_candidate uses only (a), the two prescribed +0.003 limits, and minimum feature count. "
        "M5 predictions are asserted equal to unchanged LIN2 within absolute 1e-9 in all 29 folds. "
        "Existing defaults, methods, Results and tables are unchanged."
    )
    record_result(base, 14, "Linear-model ablation (5.1)", setup, tables)
    displayed = {name: pd.read_csv(base / "docs" / "tables" / "result-14" / f"{name}.csv") for name in list(tables)[:6]}
    update_report(base, "5.1 Ablation", setup, displayed)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--item", choices=["5.1"], required=True)
    parser.add_argument("--verify-repeat", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    base = Path.cwd()
    run_ablation(base)
    if args.verify_repeat:
        folder = base / "docs" / "tables" / "result-14"
        first = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.glob("*.csv")}
        run_ablation(base)
        second = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.glob("*.csv")}
        if first != second:
            raise AssertionError(f"Non-identical repeated tables for {args.item}.")
        LOG.info("PASS: %s tables repeated byte-identically for %s.", len(first), args.item)


if __name__ == "__main__":
    main()
