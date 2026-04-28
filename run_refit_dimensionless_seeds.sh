#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <workspace.root> <atlas|vv>" >&2
  exit 1
fi

WORKSPACE_PATH="$1"
MODEL="$2"

cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
source /cvmfs/cms.cern.ch/cmsset_default.sh
eval "$(scramv1 runtime -sh)"

root -l -b -q "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/refit_dimensionless_background_seeds.C(\"${WORKSPACE_PATH}\",\"${MODEL}\")"
