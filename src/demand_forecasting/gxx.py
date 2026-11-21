"""Direct GXX parameter parsing, including the documented 2016-2019 layouts."""

import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from .align import sum_complete_days
from .ingest import read_weather
from .nedu import profile_fractions
from .scope import load_inputs
from .work_outputs import record_result


def parse_gxx(text: str) -> pd.DataFrame:
    separator = ";" if ";Code;" in text else ","
    rows = list(csv.reader(io.StringIO(text), delimiter=separator))
    header = next(row for row in rows if "Code" in row)
    columns = ["GXX_TST", "GXX_RER", "GXX_TOP"]
    positions = [header.index(name) for name in columns]
    pattern = r"^\s*(?:\d{1,2}-\d{1,2}-\d{4}|\d{4}-\d{2}-\d{2}) \d{1,2}:\d{2}$"
    values = [row for row in rows if row and re.fullmatch(pattern, row[0])]
    if not values:
        raise ValueError("No documented GXX clock rows found.")
    fmt = "%Y-%m-%d %H:%M" if re.match(r"^\d{4}-", values[0][0]) else "%d-%m-%Y %H:%M"
    ends = pd.to_datetime([row[0].strip() for row in values], format=fmt)
    index = pd.DatetimeIndex(ends - pd.Timedelta(hours=2)).tz_localize("UTC")
    frame = pd.DataFrame(
        {
            name: [float(row[pos].replace(",", ".")) for row in values]
            for name, pos in zip(columns, positions, strict=True)
        },
        index=index,
    )
    if frame.index.has_duplicates or not frame.index.is_monotonic_increasing or not np.isfinite(frame).all().all():
        raise ValueError("GXX hours must be unique, increasing and finite.")
    return frame


def read_gxx(base: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    parts, records = [], []
    for year in range(2016, 2026):
        if year == 2016:
            path = base / "data" / "raw" / "IC190-GXX-profiel-aardgas-2016-versie-C1.01.txt"
            text = path.read_text(encoding="utf-8-sig")
            source = path.name
        else:
            prefix = "GXX" if year < 2020 else "Profielen"
            files = list((base / "data" / "raw").glob(f"{prefix}*aardgas-{year}*.zip", case_sensitive=False))
            if len(files) != 1:
                raise ValueError(f"Expected one {year} GXX archive, got {files}.")
            with zipfile.ZipFile(files[0]) as archive:
                names = [
                    name
                    for name in archive.namelist()
                    if "gxx" in name.lower() and name.lower().endswith((".txt", ".csv"))
                ]
                if len(names) != 1:
                    raise ValueError(f"Expected one direct GXX parameter file in {files[0]}.")
                source = f"{files[0].name}::{names[0]}"
                text = archive.read(names[0]).decode("utf-8-sig")
        frame = parse_gxx(text)
        expected = pd.date_range(
            f"{year}-01-01 05:00",
            f"{year + 1}-01-01 05:00",
            freq="h",
            inclusive="left",
            tz="UTC",
        )
        if not frame.index.equals(expected):
            raise ValueError(f"GXX {year} is not a complete fixed-CET profile year.")
        parts.append(frame)
        records.append({"year": year, "read": True, "hours": len(frame), "source_file": source})
    return pd.concat(parts), pd.DataFrame(records)


def gxx_daily(base: Path, settings: dict) -> tuple[pd.Series, pd.DataFrame]:
    params, availability = read_gxx(base)
    weather = read_weather(settings["weather"], base)
    hourly = profile_fractions(params, weather["tac"], "GXX")
    return sum_complete_days(hourly, settings["timezone"], 6), availability


def run_availability(base: Path) -> None:
    _, _, settings = load_inputs(base)
    daily, availability = gxx_daily(base, settings)
    availability = availability.loc[availability["year"].between(2016, 2023)].copy()
    availability["complete_gas_days"] = [
        int((daily.index.tz_convert(settings["timezone"]).year == year).sum()) for year in availability["year"]
    ]
    record_result(
        base,
        5,
        "GXX availability and main window (1.4)",
        "Setup: direct comma/semicolon-delimited parameter parsing with decimal point/comma; "
        "day-month-year dates may have unpadded day/month. ISO dates are parsed with an explicit ISO format. "
        "Column 1 is hour ending in continuous CET: UTC hour beginning = column 1 minus two hours. "
        "All expected hourly rows are required, without interpolation. "
        "Window: 2016-2023. Validation: parser and calendar coverage, not model skill. "
        "All eight years are readable, so the main comparison window is 2016-2023; 2020-2023 is also reported.",
        {"gxx_availability": availability},
    )


if __name__ == "__main__":
    run_availability(Path.cwd())
