#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: bkgMCfit/run_fixed_endpoint_ftest.sh [options]

Options:
  --mode MODE            Input mode: mc or data10, default mc
  --yearch YEARCHANNEL  Dataset channel, default 2018e
  --pivot-mass MASS     Centering pivot in GeV, default 250
  --bins N              Log-spaced bins for the weighted F-test, default 30
  --output-dir DIR      Output directory under which CSV and plots are written
  -h, --help            Show this help

For weighted MC, the primary result is the log-binned Pearson/F-test. The
weighted unbinned likelihood ratio is diagnostic only and is not interpreted
with an ordinary Wilks p-value.
EOF
}

mode="mc"
yearch="2018e"
pivot_mass=250
bins=30
output_dir=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode) mode="$2"; shift 2 ;;
    --yearch) yearch="$2"; shift 2 ;;
    --pivot-mass) pivot_mass="$2"; shift 2 ;;
    --bins) bins="$2"; shift 2 ;;
    --output-dir) output_dir="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ "${mode}" != "mc" && "${mode}" != "data10" ]]; then
  echo "--mode must be mc or data10; full SR data is disabled before unblinding" >&2
  exit 2
fi

root -l -b -q \
  "bkgMCfit/validate_fixed_endpoint_ftest.C+(\"${yearch}\",${pivot_mass},\"${mode}\",${bins},\"${output_dir}\")"
