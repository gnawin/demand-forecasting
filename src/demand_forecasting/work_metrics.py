"""The frozen section-1 daily metrics, expressed as fractions."""

import numpy as np
import pandas as pd

from .align import daily_grid
from .metrics import evaluate


def nrmse(measured: pd.Series, predicted: pd.Series) -> float:
    if not measured.index.equals(predicted.index):
        raise ValueError("Metric support differs.")
    if measured.empty or measured.mean() <= 0 or not np.isfinite(measured).all() or not np.isfinite(predicted).all():
        raise ValueError("nRMSE needs finite paired values and a positive measured mean.")
    return float(np.sqrt(np.mean((predicted - measured) ** 2)) / measured.mean())


def score_year(frame: pd.DataFrame, predicted: pd.Series, cold_threshold: float, cold_spells: list[dict]) -> dict:
    year = int(frame["year"].iloc[0])
    measured = frame["value"]
    if not predicted.index.equals(frame.index) or not np.isfinite(predicted).all():
        raise ValueError("Prediction must cover the same finite common support.")
    grid = daily_grid(year, "Europe/Amsterdam", 6)
    original = evaluate(measured.reindex(grid), predicted.reindex(grid), "daily", cold_spells)
    heating = frame["month"].isin([10, 11, 12, 1, 2, 3])
    cold = frame["temp_c"] <= cold_threshold
    metrics = {
        "nrmse_all": nrmse(measured, predicted),
        "nrmse_heat": nrmse(measured.loc[heating], predicted.loc[heating]),
        "nrmse_cold10": nrmse(measured.loc[cold], predicted.loc[cold]) if cold.any() else np.nan,
        "peak_week": original["peak_week"]["relative_error"],
        "cold_spell_2018": np.nan,
        "cold_spell_2021": np.nan,
    }
    for spell in original["cold_spells"]:
        key = f"cold_spell_{pd.Timestamp(spell['start']).year}"
        if key in metrics and spell["mean"] is not None:
            metrics[key] = spell["mean"]["relative_error"]
    return {"year": year, "days": len(frame), "cold_threshold_c": cold_threshold, **metrics}


def summarize(by_year: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    metrics = ["nrmse_all", "nrmse_heat", "nrmse_cold10", "peak_week", "cold_spell_2018", "cold_spell_2021"]
    grouped = by_year.groupby(keys, sort=False)
    summary = grouped[metrics].mean()
    summary["peak_week_mean_absolute"] = grouped["peak_week"].agg(lambda values: values.abs().mean())
    summary["peak_week_min"] = grouped["peak_week"].min()
    summary["peak_week_max"] = grouped["peak_week"].max()
    summary["years"] = grouped["year"].nunique()
    return summary.reset_index()
