#!/usr/bin/env bash
set -euo pipefail

if (( $# > 2 )); then
  printf 'Usage: %s [run-tag] [fixedtail-baseline-dir]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
RUN_TAG=${1:-dscb_v1}
BASELINE_DIR=${2:-${SCRIPT_DIR}/runs/fixedtail_v1}
RUN_DIR=${SCRIPT_DIR}/runs/${RUN_TAG}

if [[ -e "${RUN_DIR}" ]]; then
  printf 'Run directory already exists: %s\nChoose a new run tag.\n' "${RUN_DIR}" >&2
  exit 1
fi
if [[ ! -s "${BASELINE_DIR}/attempts_combined.tsv" ||
      ! -s "${BASELINE_DIR}/region_metrics.tsv" ]]; then
  printf 'Incomplete fixed-tail baseline: %s\n' "${BASELINE_DIR}" >&2
  exit 1
fi

export LLGM_FINAL_SEED_DIR=${LLGM_FINAL_SEED_DIR:-${CMSSW_SRC}/tools/sigfit/AN_260710_sigfit_final/fit_results}
export LLGM_SIGNAL_TREE_DIR=${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}
export LLGM_SIGEFF_DIR=${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}

focused_points=(
  "17Estar 250"
  "18Estar 250"
  "18Mustar 250"
  "17Mustar 500"
  "18Estar 1000"
)
starts=(core asym)

mkdir -p "${RUN_DIR}/attempts" "${RUN_DIR}/logs"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

for item in "${focused_points[@]}"; do
  read -r label mass <<< "${item}"
  for start in "${starts[@]}"; do
    name=${label}_m${mass}_dscb_${start}
    printf 'Running %s\n' "${name}"
    root -l -b -q \
      "${SCRIPT_DIR}/fit_signal_dscb.C(\"${label}\",${mass},\"${start}\",\"${RUN_DIR}/attempts\")" \
      >"${RUN_DIR}/logs/${name}.log" 2>&1
    result=${RUN_DIR}/attempts/${name}.tsv
    if [[ ! -s "${result}" ]]; then
      printf 'Fit did not produce %s; inspect %s\n' \
        "${result}" "${RUN_DIR}/logs/${name}.log" >&2
      exit 1
    fi
  done
done

python3 "${SCRIPT_DIR}/summarize_dscb.py" \
  "${RUN_DIR}" "${BASELINE_DIR}" | tee "${RUN_DIR}/summary.txt"
printf 'Completed focused DSCB run: %s\n' "${RUN_DIR}"
