"""Distribute validated daily totals using assumed official intraday shares."""

from pathlib import Path

import numpy as np
import pandas as pd

from .align import day_labels, sum_complete_days
from .scope import load_inputs
from .work_outputs import record_result


def distribute_hourly(daily: pd.Series, hourly_shape: pd.Series) -> pd.Series:
    if daily.index.has_duplicates or hourly_shape.index.has_duplicates:
        raise ValueError("Output timestamps must be unique.")
    if not np.isfinite(daily).all() or (daily < 0).any():
        raise ValueError("Daily totals must be finite and non-negative.")
    labels = day_labels(hourly_shape.index, "Europe/Amsterdam", 6)
    starts = (labels + pd.Timedelta(hours=6)).tz_localize("Europe/Amsterdam").tz_convert("UTC")
    keep = starts.isin(daily.index)
    shape, starts = hourly_shape.loc[keep], starts[keep]
    totals = sum_complete_days(shape, "Europe/Amsterdam", 6)
    missing = daily.index.difference(totals.index)
    if len(missing):
        raise ValueError(f"Official intraday shares missing or incomplete for {missing.tolist()}.")
    if not np.isfinite(shape).all() or (shape < 0).any() or (totals <= 0).any():
        raise ValueError("Official shares must be finite, non-negative and have positive daily totals.")
    shares = shape / totals.reindex(starts).to_numpy()
    return (shares * daily.reindex(starts).to_numpy()).rename("value_gwh")


def run_hourly(base: Path) -> None:
    path = base / "results" / "work_package" / "models_2015-2025.parquet"
    if not path.exists():
        raise FileNotFoundError("Run demand_forecasting.model_comparison first to produce validated LIN2 daily totals.")
    daily = pd.read_parquet(path)["LIN2"]
    _, hourly, _ = load_inputs(base)
    result = distribute_hourly(daily, hourly["NEDU"])
    output = base / "docs" / "outputs"
    output.mkdir(parents=True, exist_ok=True)
    result.rename_axis("timestamp_utc").reset_index().to_csv(
        output / "hourly_heat_NL.csv",
        index=False,
        float_format="%.17g",
        date_format="%Y-%m-%dT%H:%M:%SZ",
        lineterminator="\n",
    )
    (output / "hourly_heat_NL.md").write_text(
        "1. The daily totals are validated against measured daily data.\n"
        "2. The intraday shares are taken from the official standard profiles. For profile users "
        "(about two thirds of the volume) the sector monitors them at hourly level itself; "
        "this project has not validated them independently.\n"
        "3. Applying the same shares to non-profile users is an assumption.\n",
        encoding="utf-8",
        newline="\n",
    )
    gas_years = day_labels(result.index, "Europe/Amsterdam", 6).year
    counts = pd.DataFrame(
        [
            {
                "year": year,
                "daily_totals_supplied": int((daily.index.tz_convert("Europe/Amsterdam").year == year).sum()),
                "output_hours": int((gas_years == year).sum()),
                "first_timestamp_utc": result.index[gas_years == year][0].isoformat(),
                "last_timestamp_utc": result.index[gas_years == year][-1].isoformat(),
            }
            for year in sorted(set(gas_years))
        ]
    )
    record_result(
        base,
        12,
        "Hourly curve as an output (4.3)",
        "Setup: item 1.6's LIN2 leave-one-year-out DIS daily totals, multiplied by the intraday shares "
        "of the official 0.75 G1A + 0.25 G2A hourly shape within each local 06:00-06:00 gas day. "
        "Window: 2015-2025 on the validated daily support; first six 2015 days have no full weather lags and are omitted. "
        "Spring/autumn DST gas days contain 23/25 hours. "
        "The table is file coverage only, not hourly validation. No hourly errors or peak comparisons are computed. "
        "Files: [hourly CSV](outputs/hourly_heat_NL.csv), [three required statements](outputs/hourly_heat_NL.md).",
        {"output_coverage": counts},
    )


if __name__ == "__main__":
    run_hourly(Path.cwd())
