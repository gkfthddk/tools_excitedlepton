#!/usr/bin/env bash
set -euo pipefail

if (( $# > 2 )); then
  printf 'Usage: %s [run-tag] [toys-per-point]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TOOLS_DIR=$(cd "${SCRIPT_DIR}/../.." && pwd)
RUN_TAG=${1:-focused_t200}
TOYS=${2:-200}
RUN_DIR=${SCRIPT_DIR}/runs/${RUN_TAG}

if [[ -e "${RUN_DIR}" ]]; then
  printf 'Run directory already exists: %s\nChoose a new run tag.\n' "${RUN_DIR}" >&2
  exit 1
fi
mkdir -p "${RUN_DIR}"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "${TOOLS_DIR}"
export MPLCONFIGDIR=/tmp/matplotlib-$(id -u)
mkdir -p "${MPLCONFIGDIR}"

points=(
  "17Estar 250 26082501"
  "18Estar 250 26082502"
  "18Mustar 250 26082503"
  "17Mustar 500 26082504"
  "18Estar 1000 26082505"
)

for item in "${points[@]}"; do
  read -r label mass seed <<< "${item}"
  printf 'Running nominal GOF %s M%s with %s toys\n' "${label}" "${mass}" "${TOYS}"
  python3 "${SCRIPT_DIR}/run_nominal_signal_gof.py" \
    --label "${label}" \
    --mass "${mass}" \
    --toys "${TOYS}" \
    --seed "${seed}" \
    --output-dir "${RUN_DIR}" \
    >"${RUN_DIR}/gof_${label}_m${mass}.log" 2>&1
done

python3 "${SCRIPT_DIR}/summarize_nominal_gof.py" "${RUN_DIR}" \
  | tee "${RUN_DIR}/summary.txt"
printf 'Completed focused nominal GOF: %s\n' "${RUN_DIR}"
