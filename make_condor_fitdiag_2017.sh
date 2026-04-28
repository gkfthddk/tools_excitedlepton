#!/usr/bin/env bash
set -euo pipefail

WORK_DIR="$(pwd)"
CARDS_DIR="bias_workspaces_17e"
TOYS_DIR="bias_workspaces_17e"
OUT_DIR="bias_workspaces_17e"
TAG="17e"
TOYS=1000
CMSSW_BASE="/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src"
LOG_DIR="condor_logs_fitdiag_2017"
JOBS_FILE="fitdiag_2017.jobs"
SUBMIT_FILE="fitdiag_2017.sub"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cards-dir) CARDS_DIR="$2"; shift 2 ;;
    --toys-dir) TOYS_DIR="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    --tag) TAG="$2"; shift 2 ;;
    --toys) TOYS="$2"; shift 2 ;;
    --cmssw-base) CMSSW_BASE="$2"; shift 2 ;;
    --work-dir) WORK_DIR="$2"; shift 2 ;;
    --log-dir) LOG_DIR="$2"; shift 2 ;;
    --jobs-file) JOBS_FILE="$2"; shift 2 ;;
    --submit-file) SUBMIT_FILE="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

case "${CARDS_DIR}" in /*) ;; *) CARDS_DIR="${WORK_DIR}/${CARDS_DIR}" ;; esac
case "${TOYS_DIR}" in /*) ;; *) TOYS_DIR="${WORK_DIR}/${TOYS_DIR}" ;; esac
case "${OUT_DIR}" in /*) ;; *) OUT_DIR="${WORK_DIR}/${OUT_DIR}" ;; esac
case "${LOG_DIR}" in /*) ;; *) LOG_DIR="${WORK_DIR}/${LOG_DIR}" ;; esac
case "${JOBS_FILE}" in /*) ;; *) JOBS_FILE="${WORK_DIR}/${JOBS_FILE}" ;; esac
case "${SUBMIT_FILE}" in /*) ;; *) SUBMIT_FILE="${WORK_DIR}/${SUBMIT_FILE}" ;; esac

mkdir -p "${LOG_DIR}"

models=("dijet" "vv" "atlas")
expecteds=(2 1 0)

> "${JOBS_FILE}"
for mass in {250..5000..250}; do
  card="${CARDS_DIR}/bias-shapes-Mllg-${mass}.txt"
  if [[ ! -f "${card}" ]]; then
    continue
  fi
  for model in "${models[@]}"; do
    for exp in "${expecteds[@]}"; do
      echo "${mass} ${model} ${exp}" >> "${JOBS_FILE}"
    done
  done
done

cat > "${SUBMIT_FILE}" <<EOF
universe = vanilla
executable = ${WORK_DIR}/CMSSW_14_1_0_pre4/src/tools/condor_fitdiag_job.sh
arguments = ${CARDS_DIR} ${TOYS_DIR} ${OUT_DIR} ${TAG} ${TOYS} \$(MASS) \$(MODEL) \$(EXP) ${CMSSW_BASE}
output = ${LOG_DIR}/fitdiag_\$(MASS)_\$(MODEL)_\$(EXP).out
error = ${LOG_DIR}/fitdiag_\$(MASS)_\$(MODEL)_\$(EXP).err
log = ${LOG_DIR}/fitdiag_\$(MASS)_\$(MODEL)_\$(EXP).log
request_cpus = 1
request_memory = 2000
getenv = True
should_transfer_files = NO
queue MASS MODEL EXP from ${JOBS_FILE}
EOF

echo "Wrote ${JOBS_FILE}"
echo "Wrote ${SUBMIT_FILE}"
echo "Submit with: condor_submit ${SUBMIT_FILE}"
