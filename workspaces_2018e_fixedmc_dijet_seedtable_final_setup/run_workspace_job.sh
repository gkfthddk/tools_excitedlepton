#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <mass> <macro>" >&2
  exit 2
fi

MASS="$1"
ROOT_MACRO="$2"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

if [[ ! -f "${ROOT_MACRO}" ]]; then
  echo "Workspace macro not found for mass ${MASS}: ${ROOT_MACRO}" >&2
  exit 1
fi

MACRO_NAME="$(basename "${ROOT_MACRO}")"
WORKSPACE_OUT=""
if [[ "${MACRO_NAME}" =~ ^makeRooMultiPdfWorkspace_(.+)\.C$ ]]; then
  WORKSPACE_OUT="${SCRIPT_DIR}/workspace${BASH_REMATCH[1]}.root"
fi
if [[ -n "${WORKSPACE_OUT}" && -s "${WORKSPACE_OUT}" ]]; then
  echo "Skipping workspace for mass ${MASS}: existing ${WORKSPACE_OUT}"
  exit 0
fi

echo "Running workspace macro: ${ROOT_MACRO}"
root -l -b -q "${ROOT_MACRO}"
if [[ -n "${WORKSPACE_OUT}" && ! -s "${WORKSPACE_OUT}" ]]; then
  echo "Workspace output missing after ROOT macro for mass ${MASS}: ${WORKSPACE_OUT}" >&2
  exit 1
fi

