#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

NUM_TOYS="${NUM_TOYS:-100}"
pivots=("7.0:p7p0" "7.5:p7p5" "8.0:p8p0" "18.0:p18p0")

for pivot_spec in "${pivots[@]}"; do
  IFS=: read -r _ pivot_tag <<< "${pivot_spec}"
  python3 summarize_bias_closure.py \
    --input "dijet:18edijet:ws_18e_dj_o_${pivot_tag}_t${NUM_TOYS}" \
    --input "vv:18evv:ws_18e_vv_o_${pivot_tag}_t${NUM_TOYS}" \
    --input "atlas:18eatlas:ws_18e_at_o_${pivot_tag}_t${NUM_TOYS}" \
    --expected-files 198 \
    --expected-toys "${NUM_TOYS}" \
    --output-dir "bias_report_18e_${pivot_tag}_t${NUM_TOYS}"
done

python3 - "${NUM_TOYS}" <<'PY'
import csv
import sys
from pathlib import Path

num_toys = sys.argv[1]
pivots = ((7.0, "p7p0"), (7.5, "p7p5"), (8.0, "p8p0"), (18.0, "p18p0"))
output = Path(f"pivot_scan_18e_t{num_toys}_summary.csv")
fields = [
    "pivot_gev", "max_abs_inclusive_pull", "inclusive_truth", "inclusive_injection",
    "inclusive_mass", "inclusive_model", "max_abs_clean_pull", "clean_truth",
    "clean_injection", "clean_mass", "clean_model", "fixed_bad_status_fraction",
    "fixed_invalid_error_fraction", "passes_inclusive", "passes_clean",
]
rows_out = []

for pivot, tag in pivots:
    path = Path(f"bias_report_18e_{tag}_t{num_toys}/fitdiag_inclusive_clean.csv")
    with path.open(newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["fit_type"] == "fixed"]
    inclusive = max(rows, key=lambda row: abs(float(row["median_pull_inclusive"])))
    clean = max(rows, key=lambda row: abs(float(row["median_pull_clean"])))
    total = sum(int(row["nentries"]) for row in rows)
    bad = sum(int(row["bad_status_count"]) for row in rows)
    invalid = sum(int(row["invalid_error_count"]) for row in rows)
    max_inclusive = abs(float(inclusive["median_pull_inclusive"]))
    max_clean = abs(float(clean["median_pull_clean"]))
    rows_out.append({
        "pivot_gev": pivot,
        "max_abs_inclusive_pull": max_inclusive,
        "inclusive_truth": inclusive["truth"],
        "inclusive_injection": inclusive["injection"],
        "inclusive_mass": inclusive["mass"],
        "inclusive_model": inclusive["model"],
        "max_abs_clean_pull": max_clean,
        "clean_truth": clean["truth"],
        "clean_injection": clean["injection"],
        "clean_mass": clean["mass"],
        "clean_model": clean["model"],
        "fixed_bad_status_fraction": bad / total,
        "fixed_invalid_error_fraction": invalid / total,
        "passes_inclusive": max_inclusive < 0.5,
        "passes_clean": max_clean < 0.5,
    })

with output.open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows_out)
print(f"Wrote {output}")
PY
