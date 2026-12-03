"""Descriptive publisher figures and yearly weather response, not model skill."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .learned import daily_lags
from .scope import load_inputs
from .work_outputs import record_result


def run_publisher(base: Path) -> None:
    volumes = pd.read_csv(base / "data" / "reference" / "nedu_annual_volumes.csv")
    table = volumes[
        ["year", "mcf_year_mean", "mismatch_pct", "weather_corrected_volume_mln_m3", "source_file", "source_page"]
    ]
    record_result(
        base,
        10,
        "Publisher's own figures (4.1)",
        "Setup: direct selection from the extracted annual-volume table, retaining source file/page. "
        "Window: 2015-2023. Validation: the publisher's figures, not independently measured model skill. "
        "MCF is dimensionless; mismatch is percent; weather-corrected volume is million m3.",
        {"publisher_figures": table},
    )


def response_design(frame: pd.DataFrame) -> np.ndarray:
    return np.column_stack(
        [
            np.ones(len(frame)),
            np.maximum(0, 15.5 - frame["temp_c"]),
            np.maximum(0, 15.5 - frame["T7"]),
            frame["weekend"],
        ]
    )


def yearly_response(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    records, totals = [], []
    for year, group in frame.groupby("year"):
        observed = group.dropna(subset=["value"])
        design = response_design(observed)
        coefficients, _, rank, _ = np.linalg.lstsq(design, observed["value"], rcond=None)
        if rank != 4:
            raise ValueError(f"Rank-deficient descriptive weather-response design in {year}.")
        predicted = pd.Series(response_design(frame) @ coefficients, index=frame.index)
        annual = predicted.groupby(frame["year"]).sum()
        records.append(
            {
                "year": year,
                "observed_days": len(observed),
                "intercept_gwh_day": coefficients[0],
                "temp_response": coefficients[1],
                "T7_response": coefficients[2],
                "weekend_coefficient_gwh_day": coefficients[3],
                "response_gwh_day_degree": coefficients[1] + coefficients[2],
                "weather_normalized_annual_gwh": annual.mean(),
            }
        )
        totals.extend(
            [
                {"coefficient_year": year, "weather_year": weather_year, "predicted_annual_gwh": total}
                for weather_year, total in annual.items()
            ]
        )
    return pd.DataFrame(records), pd.DataFrame(totals)


def run_response(base: Path) -> None:
    daily, _, _ = load_inputs(base)
    frame = daily_lags(daily)
    response, totals = yearly_response(frame)
    record_result(
        base,
        11,
        "Yearly descriptive weather response (4.2)",
        "Setup: each year's OLS value ~ 1 + h(temp_c) + h(T7) + weekend, with h(c)=max(0,15.5-c). "
        "Window: coefficient and weather years 2015-2025. Validation: descriptive, in-sample fits; "
        "these figures are not held-out model skill or causal effects. Response is the sum of the two heating coefficients. "
        "Weather-normalized annual GWh is the unweighted mean of eleven annual totals predicted using each coefficient vector "
        "on each weather year's actual calendar and weather. No annual rescaling is applied to this descriptive statistic. "
        "The first six days of 2015 lack full T7 history and are excluded, as required by the lag definition; "
        "missing days are not extrapolated.",
        {"yearly_response": response, "weather_year_totals": totals},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--item", choices=["4.1", "4.2"], default="4.1")
    args = parser.parse_args()
    (run_publisher if args.item == "4.1" else run_response)(Path.cwd())
