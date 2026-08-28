#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
RUN_TAG=${1:-focused_v1}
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

for label in 17Estar 17Mustar 18Estar 18Mustar; do
  final_file=${LLGM_FINAL_SEED_DIR}/AN_260710rangefix_finalmllg${label}fitResult.txt
  legacy_file=${LLGM_LEGACY_SEED_DIR}/230220mllg${label}fitResult.txt
  [[ -s "${final_file}" ]] || { printf 'Missing %s\n' "${final_file}" >&2; exit 1; }
  [[ -s "${legacy_file}" ]] || { printf 'Missing %s\n' "${legacy_file}" >&2; exit 1; }
done

for item in "${focused_points[@]}"; do
  read -r label mass <<< "${item}"
  year=${label:0:2}
  channel=${label:2}
  tree=${LLGM_SIGNAL_TREE_DIR}/Official20${year}UL${channel}_m${mass}.root
  efficiency=${LLGM_SIGEFF_DIR}/pu230315_tuneP_Official20${year}UL${channel}_m${mass}.root
  [[ -s "${tree}" ]] || { printf 'Missing %s\n' "${tree}" >&2; exit 1; }
  [[ -s "${efficiency}" ]] || { printf 'Missing %s\n' "${efficiency}" >&2; exit 1; }
done

mkdir -p "${RUN_DIR}/attempts" "${RUN_DIR}/logs"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

for item in "${focused_points[@]}"; do
  read -r label mass <<< "${item}"
  for seed in final legacy; do
    name=${label}_m${mass}_${seed}
    printf 'Running %s\n' "${name}"
    root -l -b -q \
      "${SCRIPT_DIR}/fit_signal_multistart.C(\"${label}\",${mass},\"${seed}\",\"${RUN_DIR}/attempts\")" \
      >"${RUN_DIR}/logs/${name}.log" 2>&1
    result=${RUN_DIR}/attempts/${name}.tsv
    if [[ ! -s "${result}" ]]; then
      printf 'Fit did not produce %s; inspect %s\n' \
        "${result}" "${RUN_DIR}/logs/${name}.log" >&2
      exit 1
    fi
  done
done

python3 "${SCRIPT_DIR}/summarize_multistart.py" "${RUN_DIR}" | tee "${RUN_DIR}/summary.txt"
printf 'Completed focused multi-start run: %s\n' "${RUN_DIR}"
