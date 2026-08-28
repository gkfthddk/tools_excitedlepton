#!/usr/bin/env python3
import argparse
import csv
import math
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Summarize the 2018e shared-tail multistart fits."
    )
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()

    paths = sorted((args.run_dir / "results").glob("*_summary.tsv"))
    if not paths:
        raise RuntimeError(f"no summary files under {args.run_dir / 'results'}")

    rows = []
    for path in paths:
        with path.open(newline="") as handle:
            parsed = list(csv.DictReader(handle, delimiter="\t"))
        if len(parsed) != 1:
            raise RuntimeError(f"{path}: expected one row, found {len(parsed)}")
        row = parsed[0]
        row["source"] = str(path)
        rows.append(row)

    def valid(row):
        return (
            int(row["status"]) == 0
            and int(row["cov_qual"]) == 3
            and math.isfinite(float(row["edm"]))
            and math.isfinite(float(row["min_nll"]))
            and int(row["tail_boundary_count"]) == 0
            and int(row["core_boundary_count"]) == 0
        )

    valid_rows = [row for row in rows if valid(row)]
    finite_nlls = [
        float(row["min_nll"])
        for row in rows
        if math.isfinite(float(row["min_nll"]))
    ]
    reference = min(finite_nlls) if finite_nlls else None
    rows.sort(key=lambda row: float(row["min_nll"]))

    output = args.run_dir / "multistart_summary.tsv"
    fieldnames = [
        "start",
        "strict_valid",
        "delta_nll",
        "status",
        "cov_qual",
        "edm",
        "min_nll",
        "alpha",
        "n",
        "tail_boundary_count",
        "core_boundary_count",
        "num_entries",
        "sum_weights",
        "source",
    ]
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            out = {key: row.get(key, "") for key in fieldnames}
            out["strict_valid"] = int(valid(row))
            out["delta_nll"] = (
                f"{float(row['min_nll']) - reference:.12g}"
                if reference is not None
                else "nan"
            )
            writer.writerow(out)

    print(f"wrote {output}")
    for row in rows:
        delta = float(row["min_nll"]) - reference if reference is not None else math.nan
        print(
            f"{row['start']:>7s} valid={int(valid(row))} "
            f"status={row['status']} cov={row['cov_qual']} "
            f"dNLL={delta:.6g} alpha={float(row['alpha']):.6g} "
            f"n={float(row['n']):.6g} boundaries="
            f"{row['tail_boundary_count']}/{row['core_boundary_count']}"
        )
    return 0 if valid_rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
