#!/usr/bin/env bash
set -euo pipefail

if (( $# != 4 )); then
  printf 'Usage: %s LABEL MASS CANDIDATE RUN_DIR\n' "$0" >&2
  exit 2
fi

LABEL=$1
MASS=$2
CANDIDATE=$3
RUN_DIR=$4
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
NAME=${LABEL}_m${MASS}_${CANDIDATE}

mkdir -p "${RUN_DIR}/attempts" "${RUN_DIR}/logs"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

root -l -b -q \
  "${SCRIPT_DIR}/fit_signal_multistart.C(\"${LABEL}\",${MASS},\"${CANDIDATE}\",\"${RUN_DIR}/attempts\",\"fixed_tail\")" \
  >"${RUN_DIR}/logs/${NAME}.root.log" 2>&1

test -s "${RUN_DIR}/attempts/${NAME}.tsv"
