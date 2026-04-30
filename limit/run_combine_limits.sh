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

mkdir -p "${OUTPUT_DIR}"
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
  if (( DRY_RUN == 1 )); then
    echo "${COMBINE_CMD} -M AsymptoticLimits ${card} --run blind"
    echo "mv higgsCombineTest.AsymptoticLimits.mH120.root ${out}"
    continue
  fi
  "${COMBINE_CMD}" -M AsymptoticLimits "${card}" --run blind
  mv higgsCombineTest.AsymptoticLimits.mH120.root "${out}"
done
