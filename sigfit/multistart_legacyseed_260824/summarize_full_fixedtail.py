#!/usr/bin/env python3
"""Summarize the full-grid fixed-tail final-versus-legacy decision."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()

    comparisons = read_tsv(args.run_dir / "comparison.tsv")
    regions = read_tsv(args.run_dir / "region_comparison.tsv")
    if len(comparisons) != 88 or len(regions) != 88:
        raise RuntimeError(
            f"expected 88 mass points, found {len(comparisons)} and {len(regions)}"
        )

    region_by_key = {
        (row["year_channel"], row["mass_GeV"]): row for row in regions
    }
    selected = Counter(row["selected_seed"] for row in comparisons)
    status = Counter(row["selection_status"] for row in comparisons)
    both_valid = sum(
        int(row["final_valid"]) == 1 and int(row["legacy_valid"]) == 1
        for row in comparisons
    )
    comparable = [
        row
        for row in comparisons
        if int(row["final_valid"]) == 1 and int(row["legacy_valid"]) == 1
    ]
    final_better_nll = sum(
        float(row["legacy_minus_final_min_nll"]) > 0.0 for row in comparable
    )
    final_better_full_pull = 0
    final_better_shoulder_pull = 0
    for row in comparable:
        region = region_by_key[(row["year_channel"], row["mass_GeV"])]
        final_better_full_pull += float(region["final_over_legacy_full"]) < 1.0
        final_better_shoulder_pull += (
            float(region["final_over_legacy_high_shoulder"]) < 1.0
        )

    print(f"mass points: {len(comparisons)}")
    print(f"both candidates strict-valid: {both_valid}/88")
    print(f"strict-valid selections: {status['strict_valid']}/88")
    print(
        f"selected tail: final={selected['final']}, legacy={selected['legacy']}"
    )
    print(f"final lower NLL: {final_better_nll}/{len(comparable)} comparable")
    print(
        "final lower full-range mean pull2: "
        f"{final_better_full_pull}/{len(comparable)} comparable"
    )
    print(
        "final lower high-shoulder mean pull2: "
        f"{final_better_shoulder_pull}/{len(comparable)} comparable"
    )
    return 0 if status["strict_valid"] == 88 else 1


if __name__ == "__main__":
    raise SystemExit(main())
