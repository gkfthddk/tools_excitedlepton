#!/usr/bin/env python3
"""Select focused DSCB fits and compare them with the fixed-tail baseline."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def as_float(row: dict[str, str], field: str) -> float:
    return float(row[field])


def valid(row: dict[str, str]) -> tuple[bool, str]:
    issues = []
    if int(row["status"]) != 0:
        issues.append(f"status={row['status']}")
    if int(row["cov_qual"]) != 3:
        issues.append(f"covQual={row['cov_qual']}")
    if int(row["boundary_count"]) != 0:
        issues.append(f"boundaries={row['boundary_count']}")
    for field in ("edm", "min_nll", "chi2_ndf"):
        if not math.isfinite(as_float(row, field)):
            issues.append(f"nonfinite_{field}")
    return not issues, ";".join(issues) if issues else "none"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("baseline_dir", type=Path)
    args = parser.parse_args()

    attempts = []
    for path in sorted((args.run_dir / "attempts").glob("*.tsv")):
        rows = read_tsv(path)
        if len(rows) != 1:
            raise RuntimeError(f"{path}: expected one row")
        row = dict(rows[0])
        is_valid, issues = valid(row)
        row["valid"] = int(is_valid)
        row["validity_issues"] = issues
        row["attempt_file"] = str(path.resolve())
        attempts.append(row)
    if len(attempts) != 10:
        raise RuntimeError(f"expected 10 DSCB attempts, found {len(attempts)}")

    groups: dict[tuple[str, int], list[dict[str, object]]] = {}
    for row in attempts:
        key = (str(row["year_channel"]), int(row["mass_GeV"]))
        groups.setdefault(key, []).append(row)

    selected = []
    for key, rows in sorted(groups.items()):
        if {str(row["start"]) for row in rows} != {"core", "asym"}:
            raise RuntimeError(f"{key}: expected core and asym starts")
        candidates = [row for row in rows if int(row["valid"])]
        if not candidates:
            candidates = [
                row
                for row in rows
                if int(row["status"]) == 0
                and math.isfinite(as_float(row, "min_nll"))
            ]
        if not candidates:
            raise RuntimeError(f"{key}: no converged DSCB attempt")
        choice = min(candidates, key=lambda row: as_float(row, "min_nll"))
        choice = dict(choice)
        choice["selection_status"] = (
            "strict_valid" if int(choice["valid"]) else "no_strict_valid"
        )
        selected.append(choice)

    baseline_attempts = read_tsv(args.baseline_dir / "attempts_combined.tsv")
    baseline_regions = read_tsv(args.baseline_dir / "region_metrics.tsv")
    baseline_fit = {
        (row["year_channel"], int(row["mass_GeV"])): row
        for row in baseline_attempts
        if row["seed"] == "final"
    }
    baseline_region = {
        (row["year_channel"], int(row["mass_GeV"])): row
        for row in baseline_regions
        if row["tail_candidate"] == "final"
    }

    comparison = []
    for row in selected:
        key = (str(row["year_channel"]), int(row["mass_GeV"]))
        old = baseline_fit[key]
        old_region = baseline_region[key]
        comparison.append(
            {
                "year_channel": key[0],
                "mass_GeV": key[1],
                "dscb_start": row["start"],
                "dscb_selection_status": row["selection_status"],
                "baseline_chi2_ndf": old["chi2_ndf"],
                "dscb_chi2_ndf": row["chi2_ndf"],
                "dscb_over_baseline_chi2_ndf": as_float(row, "chi2_ndf")
                / as_float(old, "chi2_ndf"),
                "baseline_full_mean_pull2": old_region["full_mean_pull2"],
                "dscb_full_mean_pull2": row["full_mean_pull2"],
                "dscb_over_baseline_full_pull2": as_float(
                    row, "full_mean_pull2"
                )
                / as_float(old_region, "full_mean_pull2"),
                "baseline_shoulder_mean_pull2": old_region[
                    "high_shoulder_mean_pull2"
                ],
                "dscb_shoulder_mean_pull2": row["high_shoulder_mean_pull2"],
                "dscb_over_baseline_shoulder_pull2": as_float(
                    row, "high_shoulder_mean_pull2"
                )
                / as_float(old_region, "high_shoulder_mean_pull2"),
                "dscb_max_abs_pull": row["max_abs_pull"],
                "dscb_count_abs_pull_above3": row["count_abs_pull_above3"],
                "dscb_longest_same_sign_run": row["longest_same_sign_run"],
                "dscb_boundary_count": row["boundary_count"],
            }
        )

    write_tsv(args.run_dir / "attempts_combined.tsv", attempts)
    write_tsv(args.run_dir / "selected.tsv", selected)
    write_tsv(args.run_dir / "comparison_to_fixedtail.tsv", comparison)

    print("year-channel mass  chi2 DSCB/base  full pull2 ratio  shoulder ratio")
    for row in comparison:
        print(
            f"{row['year_channel']:>12} {row['mass_GeV']:>4}  "
            f"{float(row['dscb_chi2_ndf']):>5.2f}/"
            f"{float(row['baseline_chi2_ndf']):<5.2f}  "
            f"{float(row['dscb_over_baseline_full_pull2']):>16.3f}  "
            f"{float(row['dscb_over_baseline_shoulder_pull2']):>14.3f}"
        )
    print(f"Wrote {args.run_dir / 'comparison_to_fixedtail.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
