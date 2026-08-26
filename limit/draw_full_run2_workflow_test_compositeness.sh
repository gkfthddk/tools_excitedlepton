#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUTPUT_DIR="${SCRIPT_DIR}/AN260710_limit_20260710/plots_fullrun2_workflow_test_v1"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib-$(id -u)}"
mkdir -p "${MPLCONFIGDIR}" "${OUTPUT_DIR}"

cd "${TOOLS_DIR}"
limit/draw_full_run2_workflow_test_limits.sh

for channel in eeg mmg; do
  # Presentation version: use only masses with an actual 2016+2017+2018
  # combined limit.  No historical manual endpoint is added.
  python3 limit/draw_compositeness_limits.py \
    --channel "${channel}" \
    --limits-csv "${OUTPUT_DIR}/expected_limits_mixed_lumi_${channel}.csv" \
    --conversion-mode legacy-power \
    --hide-conversion-label \
    --allow-partial \
    --output-prefix "${OUTPUT_DIR}/compositeness_fullrun2_${channel}_m5000" \
    --cms-extra-text "Work in progress" \
    --luminosity-label '137.1 fb$^{-1}$ (13 TeV)' \
    --plot-title "2016+2017+2018" \
    --x-min 250 \
    --x-max 5000 \
    --y-max 50 \
    --force

  # Legacy-comparison version: reproduce the historical manual 6000 GeV
  # prescription, which reuses the 5000 GeV Full Run 2 cross-section limit.
  python3 limit/draw_compositeness_limits.py \
    --channel "${channel}" \
    --limits-csv "${OUTPUT_DIR}/expected_limits_mixed_lumi_${channel}.csv" \
    --conversion-mode legacy-power \
    --include-legacy-manual-6000 \
    --hide-conversion-label \
    --allow-partial \
    --output-prefix "${OUTPUT_DIR}/compositeness_fullrun2_${channel}_m6000_legacy_manual" \
    --cms-extra-text "Work in progress" \
    --luminosity-label '137.1 fb$^{-1}$ source limits (13 TeV)' \
    --plot-title "2016+2017+2018" \
    --x-min 250 \
    --x-max 6000 \
    --y-max 50 \
    --force
done

echo "Wrote provisional compositeness plots under ${OUTPUT_DIR}"
