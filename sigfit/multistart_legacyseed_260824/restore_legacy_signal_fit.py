#!/usr/bin/env python3
"""Validate and restore the frozen legacy signal-fit parameter tables."""

from __future__ import annotations

import argparse
import hashlib
import math
import shutil
from pathlib import Path


LABELS = ("17Estar", "17Mustar", "18Estar", "18Mustar")
EXPECTED_MASSES = tuple(range(250, 5001, 250)) + (5500, 6000)
DEFAULT_LEGACY_DIR = Path("/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit")


def validate_table(path: Path) -> None:
    masses = []
    for line_number, line in enumerate(path.read_text().splitlines(), start=1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 13:
            raise RuntimeError(
                f"{path}:{line_number}: expected 13 columns, found {len(fields)}"
            )
        values = [float(field) for field in fields]
        if not all(math.isfinite(value) for value in values):
            raise RuntimeError(f"{path}:{line_number}: non-finite value")
        mass, fit_min, fit_max, n, _, mean, _, sigma, _, alpha, _, gsigma, _ = values
        if int(mass) != mass:
            raise RuntimeError(f"{path}:{line_number}: non-integral mass {mass}")
        if not fit_min < fit_max:
            raise RuntimeError(f"{path}:{line_number}: invalid fit range")
        if n <= 0.0 or sigma <= 0.0 or gsigma <= 0.0 or alpha >= 0.0:
            raise RuntimeError(f"{path}:{line_number}: invalid PDF parameter")
        if not fit_min <= mean <= fit_max:
            raise RuntimeError(f"{path}:{line_number}: mean outside fit range")
        masses.append(int(mass))
    if tuple(masses) != EXPECTED_MASSES:
        raise RuntimeError(
            f"{path}: unexpected mass grid; expected {EXPECTED_MASSES}, found {masses}"
        )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-dir", type=Path, default=DEFAULT_LEGACY_DIR)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("sigfit/AN_260826_legacy_restored"),
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if args.check:
        for label in LABELS:
            source = args.legacy_dir / f"230220mllg{label}fitResult.txt"
            output = (
                args.output_dir
                / "fit_results"
                / f"AN_260826_legacy_restoredmllg{label}fitResult.txt"
            )
            validate_table(source)
            validate_table(output)
            if source.read_bytes() != output.read_bytes():
                raise RuntimeError(f"byte comparison failed for {label}")
        print(f"validated {args.output_dir}: 4 tables, 88 rows, byte-identical")
        return 0

    if args.output_dir.exists() and any(
        path.is_file() for path in args.output_dir.rglob("*")
    ):
        raise RuntimeError(f"output directory already exists: {args.output_dir}")
    fit_result_dir = args.output_dir / "fit_results"
    fit_result_dir.mkdir(parents=True, exist_ok=True)

    manifest_lines = ["year_channel\trows\tsha256\tsource\toutput"]
    for label in LABELS:
        source = args.legacy_dir / f"230220mllg{label}fitResult.txt"
        validate_table(source)
        output = (
            fit_result_dir
            / f"AN_260826_legacy_restoredmllg{label}fitResult.txt"
        )
        shutil.copyfile(source, output)
        if source.read_bytes() != output.read_bytes():
            raise RuntimeError(f"byte comparison failed for {label}")
        manifest_lines.append(
            f"{label}\t22\t{sha256(output)}\t{source}\t{output}"
        )

    (args.output_dir / "manifest.tsv").write_text("\n".join(manifest_lines) + "\n")
    (args.output_dir / "README.md").write_text(
        "# Frozen legacy signal fit\n\n"
        "These four 22-mass parameter tables are byte-identical validated copies "
        "of the legacy `230220mllg*fitResult.txt` files. They restore the frozen "
        "legacy one-sided CB convolved with a Gaussian; no refit or parameter "
        "regularization was applied.\n\n"
        "Use these tables only when the analysis decision is to retain the legacy "
        "signal PDF. A likelihood refit with the stabilized numerical evaluator "
        "does not reproduce the legacy point and must be treated as a different "
        "fit. Regenerate signal workspaces before applying this nominal.\n"
    )
    print(f"wrote {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
