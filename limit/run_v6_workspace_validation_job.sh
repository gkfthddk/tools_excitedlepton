#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 5 ]]; then
  echo "Usage: $0 <year-channel> <mass> <input-base> <output-base> <audit-parts-dir>" >&2
  exit 2
fi

YEAR_CHANNEL="$1"
MASS="$2"
INPUT_BASE="$3"
OUTPUT_BASE="$4"
AUDIT_PARTS_DIR="$5"

case "${YEAR_CHANNEL}" in
  2017e|2018e|2017m|2018m) ;;
  *) echo "Unsupported year-channel: ${YEAR_CHANNEL}" >&2; exit 2 ;;
esac
if [[ ! "${MASS}" =~ ^[0-9]+$ ]]; then
  echo "Mass must be a positive integer: ${MASS}" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"
REPORT="${AUDIT_PARTS_DIR}/${YEAR_CHANNEL}_${MASS}.tsv"

mkdir -p "${AUDIT_PARTS_DIR}"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${TOOLS_DIR}"

python3 limit/rebuild_dimensionless_background_workspaces.py \
  --input-base "${INPUT_BASE}" \
  --output-base "${OUTPUT_BASE}" \
  --year-channel "${YEAR_CHANNEL}" \
  --masses "${MASS}" \
  --pivot-gev 7.5 \
  --atlas2-min-2018e -0.2 \
  --strategy 0 \
  --report "${REPORT}" \
  --force

test -s "${REPORT}"
