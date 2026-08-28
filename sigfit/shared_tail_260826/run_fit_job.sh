#!/usr/bin/env bash
set -euo pipefail

if (( $# != 3 )); then
  printf 'Usage: %s START_KIND RUN_DIR JOB_DIR\n' "$0" >&2
  exit 2
fi

START_KIND=$1
RUN_DIR=$2
JOB_DIR=$3
SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src

mkdir -p "${RUN_DIR}/results" "${RUN_DIR}/logs"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${JOB_DIR}"

root -l -b -q \
  "${SCRIPT_DIR}/fit_shared_tail_18e.C(\"${START_KIND}\",\"${RUN_DIR}/results\")" \
  >"${RUN_DIR}/logs/${START_KIND}.root.log" 2>&1

test -s "${RUN_DIR}/results/shared_tail_18e_${START_KIND}_summary.tsv"
