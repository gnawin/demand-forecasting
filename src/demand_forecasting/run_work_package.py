"""Reproduce the complete numeric work package, optionally twice for byte checks."""

import argparse
import hashlib
import logging
from pathlib import Path

import pandas as pd

from .behaviour import run_publisher, run_response
from .extract_volumes import extract
from .forward import run_forward
from .gates import write_gates
from .gxx import run_availability
from .hourly_output import run_hourly
from .model_comparison import run_models
from .reconstructions import run_reconstructions
from .scope import run_scope
from .share_sensitivity import run_sensitivity

LOG = logging.getLogger(__name__)


def run_once(base: Path) -> None:
    for function in [
        extract,
        run_scope,
        run_availability,
        run_reconstructions,
        run_models,
        run_sensitivity,
        run_forward,
        run_publisher,
        run_response,
        run_hourly,
        write_gates,
    ]:
        LOG.info("Running %s", function.__name__)
        function(base)


def output_hashes(base: Path) -> dict[str, str]:
    paths = list((base / "docs" / "tables").glob("result-*/*.csv"))
    paths += list((base / "docs" / "outputs").glob("hourly_heat_NL.*"))
    paths += [base / "data" / "reference" / "nedu_annual_volumes.csv", base / "docs" / "results.md"]
    return {
        str(path.relative_to(base)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(paths)
        if path.name != "reproducibility.csv"
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-repeat", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    base = Path.cwd()
    run_once(base)
    if args.verify_repeat:
        first = output_hashes(base)
        run_once(base)
        second = output_hashes(base)
        if first != second:
            different = [name for name in first.keys() | second.keys() if first.get(name) != second.get(name)]
            raise AssertionError(f"Non-reproducible outputs: {different}")
        evidence = pd.DataFrame(
            [
                {"artifact": name, "first_sha256": digest, "second_sha256": second[name], "identical": True}
                for name, digest in first.items()
            ]
        )
        evidence.to_csv(
            base / "docs" / "tables" / "result-13" / "reproducibility.csv", index=False, lineterminator="\n"
        )
        LOG.info("PASS: %s outputs are byte-identical across two complete runs.", len(first))


if __name__ == "__main__":
    main()
