#!/usr/bin/env python3
"""Collect per-point nominal signal GOF summaries."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()
    rows = []
    for path in sorted(args.run_dir.glob("gof_*_summary.tsv")):
        with path.open(newline="") as handle:
            current = list(csv.DictReader(handle, delimiter="\t"))
        if len(current) != 1:
            raise RuntimeError(f"{path}: expected one row")
        rows.extend(current)
    if not rows:
        raise RuntimeError(f"no GOF summaries found in {args.run_dir}")
    output = args.run_dir / "summary.tsv"
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print("year-channel mass frozen-p family-p tail-p toy-fail toy-boundary")
    for row in rows:
        print(
            f"{row['year_channel']:>12} {int(row['mass_GeV']):>4} "
            f"{float(row['frozen_deviance_pvalue']):>8.4f} "
            f"{float(row['family_deviance_pvalue']):>8.4f} "
            f"{float(row['family_tail_pvalue']):>8.4f} "
            f"{float(row['family_toy_fit_failure_fraction']):>8.3f} "
            f"{float(row['family_toy_boundary_fraction']):>8.3f}"
        )
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
