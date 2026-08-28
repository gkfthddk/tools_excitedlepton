#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TOOLS_DIR=$(cd "${SCRIPT_DIR}/../.." && pwd)
RUN_TAG=${1:-focused_v1}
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
  "17Estar 250 26082511"
  "18Estar 250 26082512"
  "18Mustar 250 26082513"
  "17Mustar 500 26082514"
  "18Estar 1000 26082515"
)

for item in "${points[@]}"; do
  read -r label mass seed <<< "${item}"
  printf 'Running template CV %s M%s\n' "${label}" "${mass}"
  python3 "${SCRIPT_DIR}/run_template_cv.py" \
    --label "${label}" \
    --mass "${mass}" \
    --seed "${seed}" \
    --output-dir "${RUN_DIR}" \
    >"${RUN_DIR}/template_cv_${label}_m${mass}.log" 2>&1
done

python3 "${SCRIPT_DIR}/summarize_template_cv.py" "${RUN_DIR}" \
  | tee "${RUN_DIR}/summary.txt"
printf 'Completed focused template CV: %s\n' "${RUN_DIR}"
