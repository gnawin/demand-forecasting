"""Official-volume scope split; profile parameters are never fitted to demand."""

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .align import align_data, sum_complete_days
from .features import build_features
from .ingest import read_demand, read_weather
from .nedu import CET, profile_fractions, read_nedu
from .work_outputs import record_result


def load_inputs(base: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    settings = yaml.safe_load((base / "config.yaml").read_text(encoding="utf-8"))
    timezone = settings["timezone"]
    demand = read_demand(
        settings["carriers"]["heat"]["demand"],
        base,
        daily_label="date",
        daily_start_hour=6,
        timezone=timezone,
        years=settings["years"],
    )
    weather = read_weather(settings["weather"], base)
    daily, coverage, mode = align_data(
        demand,
        weather,
        settings["years"],
        resolution="daily",
        timezone=timezone,
        daily_start_hour=6,
    )
    if any(row["coverage"] < settings["minimum_coverage"] for row in coverage):
        raise ValueError("Work-package years must meet configured original coverage.")
    daily = build_features(daily, mode, timezone)
    params = read_nedu(settings["nedu"]["path"], base)
    years = (params.index.tz_localize(None) + CET - pd.Timedelta(hours=6)).year
    tac = (
        weather["tac"]
        .reindex(params.index)
        .where(
            years >= settings["nedu"]["new_tac_from"],
            weather["tac_old"].reindex(params.index),
        )
    )
    hourly = pd.DataFrame({name: profile_fractions(params, tac, name) for name in ("G1A", "G2A")})
    hourly["NEDU"] = 0.75 * hourly["G1A"] + 0.25 * hourly["G2A"]
    for name in hourly:
        daily[name] = sum_complete_days(hourly[name], timezone, 6).reindex(daily.index)
    return daily, hourly, settings


def profile_scope(daily: pd.DataFrame, volumes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = daily.loc[daily["year"].isin(volumes["year"])].copy()
    rows = []
    for year, group in data.groupby("year"):
        if group[["value", "G1A", "G2A"]].isna().any().any():
            raise ValueError(f"Incomplete annual scope data for {year}.")
        volume = volumes.set_index("year").loc[year]
        g1a, g2 = volume[["g1a_mln_m3", "g2_mln_m3"]].to_numpy(dtype=float) * 35.17 / 3.6
        if not np.isfinite([g1a, g2]).all() or min(g1a, g2) <= 0:
            raise ValueError(f"Invalid published volume for {year}.")
        part = group["G1A"] / group["G1A"].sum() * g1a + group["G2A"] / group["G2A"].sum() * g2
        data.loc[group.index, "profile_part"] = part
        measured = float(group["value"].sum())
        rows.append(
            {
                "year": year,
                "profile_twh": (g1a + g2) / 1000,
                "dis_twh": measured / 1000,
                "share": (g1a + g2) / measured,
            }
        )
    data["rest"] = data["value"] - data["profile_part"]
    return data, pd.DataFrame(rows)


def scope_statistics(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    groups = [(str(year), group) for year, group in data.groupby("year")]
    groups.append(("2015-2021", data))
    for period, group in groups:
        h = np.maximum(0, 15.5 - group["temp_c"].to_numpy())
        design = np.column_stack([np.ones(len(h)), h])
        for name in ("value", "profile_part", "rest"):
            values = group[name].to_numpy()
            slope = np.linalg.lstsq(design, values, rcond=None)[0][1]
            rows.append(
                {"period": period, "series": name, "mean_gwh_day": values.mean(), "slope_gwh_day_degree": slope}
            )
    return pd.DataFrame(rows)


def run_scope(base: Path) -> None:
    daily, _, _ = load_inputs(base)
    volumes = pd.read_csv(base / "data" / "reference" / "nedu_annual_volumes.csv")
    data, annual = profile_scope(daily, volumes)
    output = base / "results" / "work_package"
    output.mkdir(parents=True, exist_ok=True)
    data.to_parquet(output / "scope_daily.parquet")
    record_result(
        base,
        4,
        "Official-volume scope split (1.3)",
        "Setup: G1A and G2A shapes separately normalized over each complete calendar year's gas days, "
        "multiplied by the published category volumes (35.17 MJ/m3). Rest = measured DIS minus profile part. "
        "Window: annual shares 2015-2023; descriptive means and OLS slopes on h(temp_c), with intercept, "
        "2015-2021, per year and pooled. Validation: descriptive split, no held-out skill claim. "
        "Weekend effects are skipped because the specification does not define their estimator or denominator "
        "(raw weekend/weekday contrast versus temperature-adjusted coefficient).",
        {"annual_scope": annual, "scope_statistics": scope_statistics(data.loc[data["year"].between(2015, 2021)])},
    )


if __name__ == "__main__":
    run_scope(Path.cwd())
