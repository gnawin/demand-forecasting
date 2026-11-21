"""Frozen learned models, nested HYB, nearest-year subsets and bootstrap."""

import logging
from pathlib import Path

import numpy as np
import pandas as pd

from .learned import daily_lags, model_prediction
from .rescale import to_annual_total
from .scope import load_inputs
from .work_metrics import score_year, summarize
from .work_outputs import record_result

LOG = logging.getLogger(__name__)


def closest_years(years: list[int], heldout: int, count: int) -> list[int]:
    ordered = sorted((year for year in years if year != heldout), key=lambda year: (abs(year - heldout), year))
    if len(ordered) < count:
        raise ValueError("Not enough candidate training years.")
    if len(ordered) > count and abs(ordered[count - 1] - heldout) == abs(ordered[count] - heldout):
        raise ValueError("Unspecified closest-year tie at the training-set boundary.")
    return sorted(ordered[:count])


def hybrid_gain(by_year: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    pivot = by_year.pivot(index="year", columns="method", values="nrmse_all")
    gain = 1 - pivot["HYB"] / pivot["LIN2"]
    if not np.isfinite(gain).all() or gain.empty:
        raise ValueError("Paired finite LIN2/HYB scores required for every year.")
    rng = np.random.default_rng(0)
    boot = rng.choice(gain.to_numpy(), size=(5000, len(gain)), replace=True).mean(axis=1)
    bounds = np.quantile(boot, [0.025, 0.975])
    summary = pd.DataFrame(
        [
            {
                "mean_gain": gain.mean(),
                "positive_years": int((gain > 0).sum()),
                "years": len(gain),
                "bootstrap_lower": bounds[0],
                "bootstrap_upper": bounds[1],
                "resamples": 5000,
            }
        ]
    )
    return gain.rename("relative_gain").reset_index(), summary


def run_models(base: Path) -> None:
    daily, _, settings = load_inputs(base)
    data = daily_lags(daily).dropna(subset=["value"])
    years = list(range(2015, 2026))
    threshold = float(data["temp_c"].quantile(0.1))
    rows, limited, selection, predictions = [], [], [], []
    for year in years:
        LOG.info("Frozen models: held-out year %s", year)
        train, test = data.loc[data["year"] != year], data.loc[data["year"] == year]
        inputs = test.drop(columns="value")
        predicted = pd.DataFrame(index=test.index)
        for method in ("LIN1", "LIN2", "TREE", "HYB"):
            predicted[method] = to_annual_total(model_prediction(train, inputs, method), test["value"].sum())
            rows.append({"method": method, **score_year(test, predicted[method], threshold, settings["cold_spells"])})
        predictions.append(predicted.assign(measured=test["value"], year=year))
        for count in (1, 3):
            try:
                selected = closest_years(years, year, count)
            except ValueError as error:
                LOG.warning("Skipping %s closest-year variant for %s: %s", count, year, error)
                selection.append(
                    {"year": year, "training_count": count, "status": "skipped", "training_years": str(error)}
                )
                continue
            selection.append(
                {
                    "year": year,
                    "training_count": count,
                    "status": "done",
                    "training_years": ",".join(map(str, selected)),
                }
            )
            raw = model_prediction(train.loc[train["year"].isin(selected)], inputs, "LIN2")
            values = to_annual_total(raw, test["value"].sum())
            limited.append(
                {"method": f"LIN2_closest_{count}", **score_year(test, values, threshold, settings["cold_spells"])}
            )
    by_year = pd.DataFrame(rows)
    gain, gain_summary = hybrid_gain(by_year)
    reduced = pd.DataFrame(limited)
    output = base / "results" / "work_package"
    output.mkdir(parents=True, exist_ok=True)
    pd.concat(predictions).to_parquet(output / "models_2015-2025.parquet")
    record_result(
        base,
        7,
        "Learned models on DIS (1.6)",
        "Setup: LIN1/LIN2 use StandardScaler and RidgeCV on training years only, "
        "TREE has the frozen 300-iteration settings, HYB uses an inner leave-one-year-out LIN2 base. "
        "Window/validation: 2015-2025 outer leave-one-year-out, ten training years per fold. "
        "Weather lags are continuous; first six 2015 days dropped; missing daily observations excluded for all four models. "
        "Predictions are rescaled to the held-out measured total on this common support. "
        "Cold10 threshold is over the whole 2015-2025 evaluated period. Errors/gains are fractions. "
        "Bootstrap: 5000 year resamples, default_rng(0), percentile 95% interval. "
        "Closest-year variants run only when the selected set is unique: ties at the boundary "
        "are unspecified and skipped. Their subset means are not full-window counterparts of the references.",
        {
            "summary": summarize(by_year, ["method"]),
            "by_year": by_year,
            "hybrid_gain_by_year": gain,
            "hybrid_gain_summary": gain_summary,
            "closest_year_selection": pd.DataFrame(selection),
            "closest_year_by_year": reduced,
            "closest_year_summary": summarize(reduced, ["method"]),
        },
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_models(Path.cwd())
