"""Repeat the reconstruction comparisons at each prescribed profile share."""

from pathlib import Path

import numpy as np
import pandas as pd

from .reconstructions import compare_window, comparison_frame
from .work_metrics import summarize
from .work_outputs import record_result


def set_profile_share(frame: pd.DataFrame, share: float) -> pd.DataFrame:
    if not np.isfinite(share) or not 0 < share < 1:
        raise ValueError("Profile share must be strictly between zero and one.")
    result = frame.copy()
    measured = result.groupby("year")["value"].transform("sum")
    profile = result.groupby("year")["profile_part"].transform("sum")
    if (profile <= 0).any():
        raise ValueError("Profile totals must be positive.")
    result["profile_part"] *= share * measured / profile
    result["rest"] = result["value"] - result["profile_part"]
    return result


def run_sensitivity(base: Path) -> None:
    frame, _, settings = comparison_frame(base)
    rows = []
    for share in (0.56, 0.60, 0.65, 0.70, 0.75, 0.81):
        scaled = set_profile_share(frame, share)
        for first, methods in [(2016, ["R3", "R4", "R5"]), (2020, ["R3", "R4", "R5"]), (2015, ["R4", "R5"])]:
            by_year, _ = compare_window(scaled, list(range(first, 2024)), methods, settings["cold_spells"])
            rows.append(by_year.assign(share=share, window=f"{first}-2023"))
    by_year = pd.concat(rows, ignore_index=True)
    summary = summarize(by_year, ["window", "share", "method"])
    record_result(
        base,
        8,
        "Official-share sensitivity (1.7)",
        "Setup: multiply both published category volumes by the same per-year factor so their sum "
        "is exactly the prescribed share of that year's common-support measured DIS total. "
        "Keep the official G1A/G2 composition and daily shapes, recompute rest, and refit R4 on training years only. "
        "Windows/validation: repeat item 1.5's 2016-2023 and 2020-2023 LOYO comparisons for R3/R4/R5; "
        "also 2015-2023 for R4/R5 (GXX unavailable in 2015). "
        "Shares: 0.56, 0.60, 0.65, 0.70, 0.75, 0.81. All metrics are fractions. "
        "R5 ignores the scope split and is unchanged across shares. No result-driven tuning.",
        {"summary": summary, "by_year": by_year},
    )


if __name__ == "__main__":
    run_sensitivity(Path.cwd())
