#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "Usage: $0 <input-base> <output-base> <audit-parts-dir>" >&2
  exit 2
fi

INPUT_BASE="$1"
OUTPUT_BASE="$2"
AUDIT_PARTS_DIR="$3"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${TOOLS_DIR}"

python3 limit/validate_v6_background_model.py \
  --workspace-base "${OUTPUT_BASE}" \
  --source-base "${INPUT_BASE}" \
  --audit-parts-dir "${AUDIT_PARTS_DIR}" \
  --report "${OUTPUT_BASE}/background_fit_domain_audit.tsv" \
  --skip-cards
