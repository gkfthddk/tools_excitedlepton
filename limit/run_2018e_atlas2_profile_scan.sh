#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"

export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib-$(id -u)}"
mkdir -p "${MPLCONFIGDIR}"

if ! python3 -c 'import ROOT' >/dev/null 2>&1; then
  set +u
  source /cvmfs/cms.cern.ch/cmsset_default.sh
  cd "${CMSSW_SRC}"
  eval "$(scram runtime -sh)"
  set -u
fi

cd "${TOOLS_DIR}"
python3 limit/scan_2018e_atlas2_profile.py "$@"
