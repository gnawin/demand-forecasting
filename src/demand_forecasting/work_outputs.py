"""Persist work-package tables and their dated Result sections."""

from pathlib import Path

import pandas as pd


def markdown_table(frame: pd.DataFrame) -> str:
    def cell(value):
        if pd.isna(value):
            return ""
        if isinstance(value, float):
            return f"{value:.6g}"
        return str(value).replace("|", r"\|").replace("\n", " ")

    rows = [list(frame.columns), ["---"] * len(frame.columns)]
    rows.extend([[cell(value) for value in row] for row in frame.itertuples(index=False, name=None)])
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def record_result(base: Path, number: int, title: str, setup: str, tables: dict[str, pd.DataFrame]) -> None:
    output = base / "results" / "work_package" / f"result-{number}"
    retained = base / "docs" / "tables" / f"result-{number}"
    output.mkdir(parents=True, exist_ok=True)
    retained.mkdir(parents=True, exist_ok=True)
    section = f"## Result {number} — {title} (2026-11-21)\n\n{setup}\n"
    for name, frame in tables.items():
        path = output / f"{name}.csv"
        frame.to_csv(path, index=False, float_format="%.17g", lineterminator="\n")
        (retained / path.name).write_bytes(path.read_bytes())
        section += f"\n### {name}\n\n[CSV](tables/result-{number}/{name}.csv)\n\n"
        section += markdown_table(pd.read_csv(path)) + "\n"
    log = base / "docs" / "results.md"
    text = log.read_text(encoding="utf-8")
    marker = f"## Result {number} —"
    if marker in text:
        start = text.index(marker)
        end = text.find("\n## ", start + len(marker))
        text = text[:start] + section + (text[end:] if end >= 0 else "")
    else:
        text = text.rstrip() + "\n\n" + section
    log.write_text(text, encoding="utf-8", newline="\n")
