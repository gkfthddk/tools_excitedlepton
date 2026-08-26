#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
PRIMARY_BASE="${PRODUCTION_DIR}/outputs_fullrun2_workflow_test_v1"
SUPPLEMENTAL_BASE="${PRODUCTION_DIR}/outputs_v5"
OUTPUT_DIR="${PRODUCTION_DIR}/plots_fullrun2_workflow_test_v1"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib-$(id -u)}"
mkdir -p "${MPLCONFIGDIR}" "${OUTPUT_DIR}"

cd "${TOOLS_DIR}"
python3 limit/draw_limits.py \
  --channels eeg,mmg \
  --input-dir-eeg "${PRIMARY_BASE}/eeg" \
  --input-dir-mmg "${PRIMARY_BASE}/mmg" \
  --supplemental-input-dir-eeg "${SUPPLEMENTAL_BASE}/eeg" \
  --supplemental-input-dir-mmg "${SUPPLEMENTAL_BASE}/mmg" \
  --supplemental-above-mass 5000 \
  --required-masses 250,500,750,1000,1250,2000,2500,3000,3500,4000,4500,5000,5500,6000 \
  --primary-source-label "provisional 2016+2017+2018 (137.1 fb^-1)" \
  --supplemental-source-label "validated 2017+2018 v5 (101.2 fb^-1)" \
  --source-transition-label "2017+2018 only" \
  --connect-source-segments \
  --title '137.1 fb$^{-1}$ ($M\leq5$ TeV), 101.2 fb$^{-1}$ ($M>5$ TeV), 13 TeV' \
  --title-size 14 \
  --cms-extra-text "Work in progress" \
  --include-theory \
  --theory-table limit/theory_curves_compositeness_scales.tsv \
  --theory-y-column sigma_times_B_fb \
  --x-min 250 \
  --x-max 6000 \
  --y-min 5e-3 \
  --y-max 1e1 \
  --output "${OUTPUT_DIR}/expected_limits_mixed_lumi.png" \
  --limits-csv-output-dir "${OUTPUT_DIR}" \
  --provenance-output "${OUTPUT_DIR}/expected_limits_mixed_lumi.provenance.json"

echo "Wrote mixed-grid workflow-test plots under ${OUTPUT_DIR}"
