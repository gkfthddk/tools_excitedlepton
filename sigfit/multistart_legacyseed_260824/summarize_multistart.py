#!/usr/bin/env python3
"""Validate focused signal-fit attempts and select the lowest valid minNLL."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


NUMERIC_FIELDS = {
    "mass_GeV": int,
    "fit_min_GeV": float,
    "fit_max_GeV": float,
    "num_entries": int,
    "sum_weights": float,
    "status": int,
    "cov_qual": int,
    "edm": float,
    "min_nll": float,
    "chi2_ndf": float,
    "n": float,
    "mean": float,
    "sigma": float,
    "alpha": float,
    "Gsigma": float,
    "boundary_count": int,
}


def read_attempt(path: Path) -> dict[str, object]:
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if len(rows) != 1:
        raise RuntimeError(f"{path}: expected one result row, found {len(rows)}")
    row: dict[str, object] = dict(rows[0])
    for field, converter in NUMERIC_FIELDS.items():
        row[field] = converter(row[field])
    row["attempt_file"] = str(path.resolve())
    issues = []
    if row["status"] != 0:
        issues.append(f"status={row['status']}")
    if row["cov_qual"] != 3:
        issues.append(f"covQual={row['cov_qual']}")
    if row["boundary_count"] != 0:
        issues.append(f"boundaries={row['boundary_count']}")
    if not math.isfinite(row["edm"]):
        issues.append("nonfinite_edm")
    if not math.isfinite(row["min_nll"]):
        issues.append("nonfinite_minNLL")
    row["valid"] = int(not issues)
    row["validity_issues"] = ";".join(issues) if issues else "none"
    return row


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--expected-attempts", type=int, default=10)
    args = parser.parse_args()

    attempt_files = sorted((args.run_dir / "attempts").glob("*.tsv"))
    attempts = [read_attempt(path) for path in attempt_files]
    if len(attempts) != args.expected_attempts:
        raise RuntimeError(
            f"expected {args.expected_attempts} attempts, found {len(attempts)}"
        )

    groups: dict[tuple[str, int], list[dict[str, object]]] = {}
    for row in attempts:
        key = (str(row["year_channel"]), int(row["mass_GeV"]))
        groups.setdefault(key, []).append(row)

    selected_rows: list[dict[str, object]] = []
    comparison_rows: list[dict[str, object]] = []
    for key in sorted(groups):
        rows = groups[key]
        by_seed = {str(row["seed"]): row for row in rows}
        if set(by_seed) != {"final", "legacy"}:
            raise RuntimeError(f"{key}: expected final and legacy seeds")
        valid = [row for row in rows if row["valid"]]
        if valid:
            selected = min(valid, key=lambda row: float(row["min_nll"]))
            selection_status = "strict_valid"
        else:
            converged = [
                row
                for row in rows
                if row["status"] == 0 and math.isfinite(float(row["min_nll"]))
            ]
            if not converged:
                raise RuntimeError(f"{key}: no converged fit attempt")
            selected = min(converged, key=lambda row: float(row["min_nll"]))
            selection_status = "no_strict_valid"
        selected_row = dict(selected)
        selected_row["selection_status"] = selection_status
        selected_rows.append(selected_row)

        final = by_seed["final"]
        legacy = by_seed["legacy"]
        delta = float(legacy["min_nll"]) - float(final["min_nll"])
        comparison_rows.append(
            {
                "year_channel": key[0],
                "mass_GeV": key[1],
                "final_valid": final["valid"],
                "legacy_valid": legacy["valid"],
                "final_min_nll": final["min_nll"],
                "legacy_min_nll": legacy["min_nll"],
                "legacy_minus_final_min_nll": delta,
                "same_nll_basin_abs_delta_lt_0p1": int(abs(delta) < 0.1),
                "selected_seed": selected["seed"],
                "selection_status": selection_status,
                "selected_status": selected["status"],
                "selected_cov_qual": selected["cov_qual"],
                "selected_edm": selected["edm"],
                "selected_boundary_count": selected["boundary_count"],
                "selected_validity_issues": selected["validity_issues"],
            }
        )

    write_tsv(args.run_dir / "attempts_combined.tsv", attempts)
    write_tsv(args.run_dir / "selected.tsv", selected_rows)
    write_tsv(args.run_dir / "comparison.tsv", comparison_rows)

    print(
        "year-channel mass  final NLL       legacy NLL      legacy-final  selected"
    )
    for row in comparison_rows:
        print(
            f"{row['year_channel']:>12} {row['mass_GeV']:>4}  "
            f"{row['final_min_nll']:>14.6f}  {row['legacy_min_nll']:>14.6f}  "
            f"{row['legacy_minus_final_min_nll']:>12.6f}  "
            f"{row['selected_seed']} ({row['selection_status']})"
        )
    print(f"Wrote {args.run_dir / 'comparison.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
