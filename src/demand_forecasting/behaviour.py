"""Descriptive publisher figures and yearly weather response, not model skill."""

from pathlib import Path

import pandas as pd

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


if __name__ == "__main__":
    run_publisher(Path.cwd())
