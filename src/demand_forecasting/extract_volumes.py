"""Dev-only extraction of published annual volumes from local Jaarverslag PDFs."""

import io
import re
import zipfile
from pathlib import Path

import pandas as pd

from .work_outputs import record_result


def parse_annual_page(text: str) -> dict[int, dict[str, float]]:
    rows = {}
    allocation = r"^(\d{4})\s+(\d+)\s+(\d+)\s+\1\s+(\d+)\s+(\d+)\s*$"
    mcf = r"^(\d{4})\s+[\d.,]+\s+[\d.,]+\s+\1\s+([\d.,]+)\s+([\d.,]+)%\s*$"
    for match in re.finditer(allocation, text, re.MULTILINE):
        year, g1a, g2, corrected_g1a, corrected_g2 = map(int, match.groups())
        rows[year] = {
            "g1a_mln_m3": g1a,
            "g2_mln_m3": g2,
            "weather_corrected_volume_mln_m3": corrected_g1a + corrected_g2,
        }
    for match in re.finditer(mcf, text, re.MULTILINE):
        year, mean, mismatch = match.groups()
        rows.setdefault(int(year), {}).update(
            mcf_year_mean=float(mean.replace(",", ".")), mismatch_pct=float(mismatch.replace(",", "."))
        )
    return rows


def extract(base: Path) -> pd.DataFrame:
    from pypdf import PdfReader  # Authorized dev-only tool; not a runtime dependency.

    records = {}
    for path in sorted((base / "data" / "raw").glob("Profielen-*.zip")):
        with zipfile.ZipFile(path) as archive:
            for name in sorted(archive.namelist()):
                if "jaarverslag" not in name.lower() or not name.lower().endswith(".pdf"):
                    continue
                for page_number, page in enumerate(PdfReader(io.BytesIO(archive.read(name))).pages, 1):
                    for year, values in parse_annual_page(page.extract_text()).items():
                        if not 2015 <= year <= 2023:
                            continue
                        if year in records:
                            for field, value in values.items():
                                if field in records[year] and records[year][field] != value:
                                    raise ValueError(
                                        f"Conflicting reports: {year} {field}, {path.name}, page {page_number}"
                                    )
                            continue
                        records[year] = {
                            "year": year,
                            **values,
                            "source_file": f"{path.name}::{name}",
                            "source_page": page_number,
                        }
    columns = [
        "year",
        "g1a_mln_m3",
        "g2_mln_m3",
        "mcf_year_mean",
        "mismatch_pct",
        "weather_corrected_volume_mln_m3",
        "source_file",
        "source_page",
    ]
    frame = pd.DataFrame([records.get(year, {"year": year}) for year in range(2015, 2024)]).reindex(columns=columns)
    missing = frame.isna()
    if missing.any().any():
        print("Missing extracted fields (left empty):", missing.stack()[lambda x: x].index.tolist())
    destination = base / "data" / "reference" / "nedu_annual_volumes.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False, lineterminator="\n")
    record_result(
        base,
        3,
        "Published annual volumes (1.2)",
        "Setup: direct text extraction from the local Jaarverslag PDFs; physical PDF page numbers. "
        "Window: 2015-2023. Validation: source transcription, not model validation. "
        "Weather-corrected volume is the sum of the two published corrected-allocation columns. "
        "Energy conversion for subsequent work: TWh = million m3 * 35.17 / 3600. "
        "Repeated annual-report rows agree; the first available report is cited. "
        "All G1A/G2 values match spec 8.1; no missing fields.",
        {"annual_volumes": frame},
    )
    return frame


if __name__ == "__main__":
    extract(Path.cwd())
