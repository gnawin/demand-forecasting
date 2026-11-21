"""Report frozen result gates; never feed their outcomes back into models."""

from pathlib import Path

import numpy as np
import pandas as pd

from .work_outputs import markdown_table, record_result


def gate_a_row(label: str, reference: float, new: float, unit: str = "percent") -> dict:
    difference = new - reference
    status = "PASS" if abs(difference) <= 1.0 and np.sign(new) == np.sign(reference) else "FAIL"
    if not np.isfinite(new):
        status = "SKIPPED"
    return {
        "comparison": label,
        "unit": unit,
        "reference": reference,
        "new": new,
        "difference": difference,
        "status": status,
    }


def gate_b(by_year: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    table = by_year.pivot(index="year", columns="method", values="nrmse_all").sort_index()
    if table.isna().any().any() or table.empty:
        raise ValueError("Gate B needs complete paired forward-year scores.")
    wins = int((table["R5_all"] < table["R3"]).sum())
    gap = float(100 * (table["R5_1"].mean() - table["R5_3"].mean()))
    decision = pd.DataFrame(
        [
            {
                "gate_b": "B1" if wins >= len(table) - 1 else "B2",
                "lin2_all_wins": wins,
                "available_years": len(table),
                "one_minus_three_year_mean_nrmse_pp": gap,
                "one_year_worse_by_more_than_1pp": gap > 1,
            }
        ]
    )
    return (100 * table).reset_index(), decision


def gate_a(base: Path) -> pd.DataFrame:
    root = base / "docs" / "tables"
    reconstruction = pd.read_csv(root / "result-6" / "summary.csv").set_index(["window", "method"])
    rows = []
    reference_short = {
        "R1": [19.0, 12.9, 15.5],
        "R2": [15.9, -13.4, -11.9],
        "R3": [10.4, 1.3, 3.3],
        "R4": [7.1, -0.9, -1.5],
        "R5": [7.2, -1.7, -3.9],
    }
    for method, values in reference_short.items():
        for metric, reference in zip(["nrmse_all", "peak_week", "cold_spell_2021"], values, strict=True):
            new = 100 * reconstruction.loc[("2020-2023", method), metric]
            rows.append(gate_a_row(f"8.2 2020-2023 {method} {metric}", reference, new))
    for method, reference in {"R1": 18.1, "R2": 15.1, "R4": 6.4, "R5": 5.8}.items():
        new = 100 * reconstruction.loc[("2015-2023", method), "nrmse_all"]
        rows.append(gate_a_row(f"8.2 2015-2023 {method} nrmse_all", reference, new))
    sensitivity = pd.read_csv(root / "result-8" / "summary.csv")
    for window, group in sensitivity.groupby("window", sort=False):
        for method, metric, bounds in [
            ("R3", "nrmse_all", (9.6, 13.1)),
            ("R3", "peak_week", (-1.7, 5.9)),
            ("R4", "nrmse_all", (6.0, 7.0)),
        ]:
            values = group.loc[group["method"] == method, metric]
            for endpoint, reference in zip(["min", "max"], bounds, strict=True):
                value = getattr(values, endpoint)()
                rows.append(
                    gate_a_row(f"8.2 share range [{window}] {method} {metric} {endpoint}", reference, 100 * value)
                )
        values = group.loc[group["method"] == "R5", "nrmse_all"]
        rows.append(gate_a_row(f"8.2 share range [{window}] R5 unchanged", 0, 100 * (values.max() - values.min())))
    models = pd.read_csv(root / "result-7" / "summary.csv").set_index("method")
    references = {
        "LIN1": [7.6, 5.7, 4.9, -4.0, -4.2, -5.7],
        "TREE": [6.4, None, None, -2.6, -7.2, -9.4],
        "LIN2": [5.7, 4.7, 3.7, -0.8, -1.2, -2.6],
        "HYB": [5.6, 4.8, 4.0, -1.1, -1.3, -6.2],
    }
    metrics = ["nrmse_all", "nrmse_heat", "nrmse_cold10", "peak_week", "cold_spell_2018", "cold_spell_2021"]
    for method, values in references.items():
        for metric, reference in zip(metrics, values, strict=True):
            if reference is not None:
                rows.append(gate_a_row(f"8.3 {method} {metric}", reference, 100 * models.loc[method, metric]))
    gain = pd.read_csv(root / "result-7" / "hybrid_gain_summary.csv").iloc[0]
    for metric, reference in [("mean_gain", 1.4), ("bootstrap_lower", -1.8), ("bootstrap_upper", 4.8)]:
        rows.append(gate_a_row(f"8.3 HYB {metric}", reference, 100 * gain[metric]))
    for metric, reference in [("positive_years", 7), ("years", 11)]:
        rows.append(gate_a_row(f"8.3 HYB {metric}", reference, float(gain[metric]), "years (exact agreement)"))
    for count, reference in [(1, 6.5), (3, 5.7)]:
        rows.append(gate_a_row(f"8.3 LIN2 closest {count}, full 2015-2025 (ties unspecified)", reference, np.nan))
    existing = pd.read_csv(base / "results" / "heat" / "tables" / "summary.csv").set_index("method")
    for method, values in {"NEDU": [12.1, 19.1], "B": [-3.1, 8.8], "C": [-1.4, 7.7]}.items():
        for metric, reference in zip(["peak_week_error_pct_mean", "nrmse_pct_mean"], values, strict=True):
            rows.append(gate_a_row(f"8.3 existing {method} {metric}", reference, existing.loc[method, metric]))
    return pd.DataFrame(rows)


def replace_report_section(text: str, title: str, body: str) -> str:
    marker = f"## {title}\n"
    start = text.index(marker)
    end = text.find("\n## ", start + len(marker))
    return text[:start] + marker + "\n" + body.rstrip() + "\n" + (text[end:] if end >= 0 else "")


def write_gates(base: Path) -> None:
    agreement = gate_a(base)
    forward = pd.read_csv(base / "docs" / "tables" / "result-9" / "by_year.csv")
    per_year, decision = gate_b(forward)
    notes = (
        "Gate A: percentages and percentage-point differences; PASS requires absolute difference <= 1.0 "
        "and the same sign, using unrounded values. The two HYB year counts agree exactly. "
        "The reference does not identify the share-sensitivity window: all computed windows are shown "
        "explicitly, without selecting one to improve agreement; unavailable R3 2015-2023 counterparts are blank. "
        "Closest-year full-window comparisons have no counterpart because the tie-break is unspecified. "
        "The reference R4/R5 learner was undocumented; current R4/R5 use the frozen LIN2, "
        "with training restricted to other years within each reported window. "
        "No difference was used to alter models, windows, metrics or inputs."
    )
    record_result(
        base, 13, "Result gates (9)", notes, {"gate_a": agreement, "gate_b_by_year_pct": per_year, "gate_b": decision}
    )
    report = base / "docs" / "overnight_report.md"
    text = report.read_text(encoding="utf-8")
    counts = agreement["status"].value_counts()
    body = (
        notes
        + "\n\n"
        + ", ".join(f"{status}: {count}" for status, count in counts.items())
        + ".\n\n"
        + markdown_table(agreement)
        + "\n"
    )
    text = replace_report_section(text, "Gate A", body)
    row = decision.iloc[0]
    table_2022 = per_year.loc[per_year["year"] == 2022]
    body = (
        f"**{row['gate_b']}**: LIN2 using all earlier years beats R3 in "
        f"{row['lin2_all_wins']} of {row['available_years']} available years.\n\n"
        f"One prior year minus three prior years: {row['one_minus_three_year_mean_nrmse_pp']:.6f} "
        f"percentage points of mean nRMSE; more than 1.0 pp: "
        f"**{'yes' if row['one_year_worse_by_more_than_1pp'] else 'no'}**.\n\n"
        "Per-year nRMSE in percent (all methods have common daily support):\n\n"
        + markdown_table(per_year)
        + "\n\n2022 separately, nRMSE in percent:\n\n"
        + markdown_table(table_2022)
    )
    text = replace_report_section(text, "Gate B", body)
    report.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    write_gates(Path.cwd())
