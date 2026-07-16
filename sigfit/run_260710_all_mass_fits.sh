#!/usr/bin/env bash
set -euo pipefail

CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
TOOLS_DIR=${CMSSW_SRC}/tools
SIGFIT_DIR=${TOOLS_DIR}/sigfit

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
cmsenv
cd "${SIGFIT_DIR}"

export LLGM_SIGNAL_TREE_DIR=${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}
export LLGM_SIGEFF_DIR=${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}
export LLGM_SIGFIT_OUTPUT_DIR=${LLGM_SIGFIT_OUTPUT_DIR:-${SIGFIT_DIR}}
export LLGM_SIGFIT_TAG=${LLGM_SIGFIT_TAG:-260710}

shopt -s nullglob
existing=("${LLGM_SIGFIT_TAG}"mllg*fitResult.txt)
if (( ${#existing[@]} > 0 )); then
  printf 'Existing %s fitResult files found. Move them away before rerun:\n' "${LLGM_SIGFIT_TAG}" >&2
  printf '  %s\n' "${existing[@]}" >&2
  exit 1
fi

root -l -b -q sigFit_230317_CBGausConv_Mllg.C
root -l -b -q sigFit_230317_CBGausConv_Mllg_17m.C
root -l -b -q sigFit_230317_CBGausConv_Mllg_18e.C
root -l -b -q sigFit_230317_CBGausConv_Mllg_18m.C

for f in "${LLGM_SIGFIT_TAG}"mllg17EstarfitResult.txt \
         "${LLGM_SIGFIT_TAG}"mllg17MustarfitResult.txt \
         "${LLGM_SIGFIT_TAG}"mllg18EstarfitResult.txt \
         "${LLGM_SIGFIT_TAG}"mllg18MustarfitResult.txt; do
  printf '%s: ' "$f"
  awk 'NF && $1 ~ /^[0-9]+$/ {n++} END {print n+0 " mass points"}' "$f"
done

root -l -b -q sigfitparam_year.C
