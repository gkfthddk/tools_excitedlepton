#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
RUN_TAG=${1:-fixedn100_v1}
RUN_DIR=${SCRIPT_DIR}/runs/${RUN_TAG}

if [[ -e "${RUN_DIR}" ]]; then
  printf 'Run directory already exists: %s\nChoose a new run tag.\n' "${RUN_DIR}" >&2
  exit 1
fi

export LLGM_FINAL_SEED_DIR=${LLGM_FINAL_SEED_DIR:-${CMSSW_SRC}/tools/sigfit/AN_260710_sigfit_final/fit_results}
export LLGM_LEGACY_SEED_DIR=${LLGM_LEGACY_SEED_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit}
export LLGM_SIGNAL_TREE_DIR=${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}
export LLGM_SIGEFF_DIR=${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}

focused_points=(
  "17Estar 250"
  "18Estar 250"
  "18Mustar 250"
  "17Mustar 500"
  "18Estar 1000"
)

mkdir -p "${RUN_DIR}/attempts" "${RUN_DIR}/logs"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

for item in "${focused_points[@]}"; do
  read -r label mass <<< "${item}"
  for seed in final legacy; do
    name=${label}_m${mass}_${seed}
    printf 'Running fixed-n candidate %s\n' "${name}"
    root -l -b -q \
      "${SCRIPT_DIR}/fit_signal_multistart.C(\"${label}\",${mass},\"${seed}\",\"${RUN_DIR}/attempts\",\"fixed_n\")" \
      >"${RUN_DIR}/logs/${name}.log" 2>&1
    result=${RUN_DIR}/attempts/${name}.tsv
    if [[ ! -s "${result}" ]]; then
      printf 'Fit did not produce %s; inspect %s\n' \
        "${result}" "${RUN_DIR}/logs/${name}.log" >&2
      exit 1
    fi
  done
done

python3 "${SCRIPT_DIR}/summarize_multistart.py" "${RUN_DIR}" \
  | tee "${RUN_DIR}/summary.txt"
python3 "${SCRIPT_DIR}/summarize_fixedtail_regions.py" \
  "${RUN_DIR}" --tail-mode fixed_n | tee "${RUN_DIR}/region_summary.txt"
printf 'Completed focused fixed-n run: %s\n' "${RUN_DIR}"
