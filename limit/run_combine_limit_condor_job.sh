#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Usage: $0 <eeg|mmg> <mass> <input-dir> <output-dir>" >&2
  exit 2
fi

CHANNEL="$1"
MASS="$2"
INPUT_DIR="$3"
OUTPUT_DIR="$4"

case "${CHANNEL}" in
  eeg|mmg) ;;
  *)
    echo "Unsupported channel: ${CHANNEL}" >&2
    exit 2
    ;;
esac
if [[ ! "${MASS}" =~ ^[0-9]+$ ]]; then
  echo "Mass must be an integer: ${MASS}" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"
CARD="${INPUT_DIR}/combine_${CHANNEL}_${MASS}.txt"

if [[ ! -f "${CARD}" ]]; then
  echo "Missing datacard: ${CARD}" >&2
  exit 1
fi
mkdir -p "${OUTPUT_DIR}" "${OUTPUT_DIR}/logs"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"

# Condor gives every job a private scratch directory. Keeping Combine's
# temporary ROOT file there avoids collisions between mass-point jobs.
WORK_DIR="${_CONDOR_SCRATCH_DIR:-${TMPDIR:-/tmp}}"
cd "${WORK_DIR}"

"${SCRIPT_DIR}/run_combine_limits.sh" \
  --channel "${CHANNEL}" \
  --input-dir "${INPUT_DIR}" \
  --output-dir "${OUTPUT_DIR}" \
  --min-mass "${MASS}" \
  --max-mass "${MASS}" \
  --robust-minimizer
