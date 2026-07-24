#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: run_combine_limits.sh [options]

Options:
  --channel NAME        Channel tag in combine_<ch>_<mass>.txt (default: eeg)
  --input-dir DIR       Directory with combine_<ch>_<mass>.txt cards
  --output-dir DIR      Directory for higgsCombineTest.AsymptoticLimits.<ch><mass>.root
  --combine-cmd CMD     combine command (default: combine)
  --min-mass N          Minimum mass to run (optional)
  --max-mass N          Maximum mass to run (optional)
  --step N              Step size filter (optional)
  --robust-minimizer    Enable pre-scan, pre-fit, and Simplex fallback
  --r-min N             POI lower bound in robust mode (default: 0)
  --r-max N             POI upper bound in robust mode (default: 5)
  --log-dir DIR         Per-mass Combine logs (default: OUTPUT_DIR/logs)
  --dry-run             Print commands without running
  -h, --help            Show this help
EOF
}

CHANNEL="eeg"
INPUT_DIR="."
OUTPUT_DIR="."
COMBINE_CMD="combine"
MIN_MASS=""
MAX_MASS=""
STEP=""
ROBUST_MINIMIZER=0
R_MIN="0"
R_MAX="5"
LOG_DIR=""
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --channel)
      CHANNEL="$2"
      shift 2
      ;;
    --input-dir)
      INPUT_DIR="$2"
      shift 2
      ;;
    --output-dir)
      OUTPUT_DIR="$2"
      shift 2
      ;;
    --combine-cmd)
      COMBINE_CMD="$2"
      shift 2
      ;;
    --min-mass)
      MIN_MASS="$2"
      shift 2
      ;;
    --max-mass)
      MAX_MASS="$2"
      shift 2
      ;;
    --step)
      STEP="$2"
      shift 2
      ;;
    --robust-minimizer)
      ROBUST_MINIMIZER=1
      shift 1
      ;;
    --r-min)
      R_MIN="$2"
      shift 2
      ;;
    --r-max)
      R_MAX="$2"
      shift 2
      ;;
    --log-dir)
      LOG_DIR="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift 1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

LOG_DIR="${LOG_DIR:-${OUTPUT_DIR}/logs}"
mkdir -p "${OUTPUT_DIR}" "${LOG_DIR}"
shopt -s nullglob
cards=( "${INPUT_DIR}/combine_${CHANNEL}_"*.txt )
if (( ${#cards[@]} == 0 )); then
  echo "No combine_${CHANNEL}_*.txt files found in ${INPUT_DIR}" >&2
  exit 1
fi

should_run_mass() {
  local mass="$1"
  if [[ -n "${MIN_MASS}" && "${mass}" -lt "${MIN_MASS}" ]]; then
    return 1
  fi
  if [[ -n "${MAX_MASS}" && "${mass}" -gt "${MAX_MASS}" ]]; then
    return 1
  fi
  if [[ -n "${STEP}" && -n "${MIN_MASS}" ]]; then
    if (((mass - MIN_MASS) % STEP != 0)); then
      return 1
    fi
  fi
  return 0
}

declare -a masses
for f in "${cards[@]}"; do
  base=$(basename "${f}")
  mass=${base#combine_${CHANNEL}_}
  mass=${mass%.txt}
  masses+=( "${mass}" )
done

IFS=$'\n' sorted=( $(printf '%s\n' "${masses[@]}" | sort -n) )
unset IFS

for mass in "${sorted[@]}"; do
  if ! should_run_mass "${mass}"; then
    continue
  fi
  card="${INPUT_DIR}/combine_${CHANNEL}_${mass}.txt"
  out="${OUTPUT_DIR}/higgsCombineTest.AsymptoticLimits.${CHANNEL}${mass}.root"
  log="${LOG_DIR}/combine_${CHANNEL}_${mass}.log"
  tag=".${CHANNEL}${mass}_run"
  temporary="higgsCombine${tag}.AsymptoticLimits.mH120.root"
  combine_args=(-M AsymptoticLimits "${card}" --run blind -n "${tag}")
  if (( ROBUST_MINIMIZER == 1 )); then
    combine_args+=(
      --rMin "${R_MIN}"
      --rMax "${R_MAX}"
      --cminPreScan
      --cminPreFit 1
      --cminDefaultMinimizerStrategy=0
      --cminFallbackAlgo Minuit2,Simplex,0:0.1
      --X-rtd MINIMIZER_freezeDisassociatedParams
    )
  fi
  if (( DRY_RUN == 1 )); then
    printf '%q ' "${COMBINE_CMD}" "${combine_args[@]}"
    printf '> %q 2>&1\n' "${log}"
    printf 'mv %q %q\n' "${temporary}" "${out}"
    continue
  fi
  echo "Running ${CHANNEL} mass ${mass}"
  if ! "${COMBINE_CMD}" "${combine_args[@]}" > "${log}" 2>&1; then
    echo "Combine exited nonzero for ${CHANNEL} mass ${mass}: ${log}" >&2
    tail -n 40 "${log}" >&2
    exit 1
  fi
  if grep -Eq \
    'MultiDimFit failed|Initial minimization failed|Minimization ended with latest status != 0 or 1|WARNING:.*fit.*failed' \
    "${log}"; then
    echo "Combine reported a fit failure for ${CHANNEL} mass ${mass}: ${log}" >&2
    grep -En \
      'MultiDimFit failed|Initial minimization failed|Minimization ended with latest status != 0 or 1|WARNING:.*fit.*failed' \
      "${log}" >&2
    exit 1
  fi
  if [[ ! -s "${temporary}" ]]; then
    echo "Missing Combine ROOT output for ${CHANNEL} mass ${mass}: ${temporary}" >&2
    exit 1
  fi
  mv "${temporary}" "${out}"
  grep -E 'Expected ( 2.5|16.0|50.0|84.0|97.5)%' "${log}" || true
done
