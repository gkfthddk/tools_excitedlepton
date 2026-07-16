#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: run_impacts.sh [options]

Options:
  --channel NAME          Channel tag in combine_<ch>_<mass>.txt (default: eeg)
  --mass N                Mass point to run (default: 3000)
  --card-dir DIR          Directory with combine_<ch>_<mass>.txt cards
                          (default: combined/<channel>)
  --output-dir DIR        Directory for impact outputs (default: impacts/<channel>)
  --expect-signal X       Expected signal for Asimov fits (default: 0)
  --toys N                Toy setting for fits (default: -1 for Asimov)
  --r-range MIN,MAX       POI range passed to combine (default: -5,5)
  --parallel N            Parallel jobs for nuisance fits (default: 8)
  --robust-fit N          robustFit value for combineTool.py (default: 1)
  --minimizer-strategy N  cminDefaultMinimizerStrategy (default: 0)
  --no-freeze-disassoc    Do not pass MINIMIZER_freezeDisassociatedParams
  --name TAG              Output tag (default: <channel><mass>)
  --dry-run               Print commands without running
  -h, --help              Show this help
EOF
}

CHANNEL="eeg"
MASS="3000"
CARD_DIR=""
OUTPUT_DIR=""
EXPECT_SIGNAL="0"
TOYS="-1"
R_RANGE="-5,5"
PARALLEL="8"
ROBUST_FIT="1"
MINIMIZER_STRATEGY="0"
FREEZE_DISASSOC=1
NAME=""
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --channel)
      CHANNEL="$2"
      shift 2
      ;;
    --mass)
      MASS="$2"
      shift 2
      ;;
    --card-dir)
      CARD_DIR="$2"
      shift 2
      ;;
    --output-dir)
      OUTPUT_DIR="$2"
      shift 2
      ;;
    --expect-signal)
      EXPECT_SIGNAL="$2"
      shift 2
      ;;
    --toys)
      TOYS="$2"
      shift 2
      ;;
    --r-range)
      R_RANGE="$2"
      shift 2
      ;;
    --parallel)
      PARALLEL="$2"
      shift 2
      ;;
    --robust-fit)
      ROBUST_FIT="$2"
      shift 2
      ;;
    --minimizer-strategy)
      MINIMIZER_STRATEGY="$2"
      shift 2
      ;;
    --no-freeze-disassoc)
      FREEZE_DISASSOC=0
      shift
      ;;
    --name)
      NAME="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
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

case "${CHANNEL}" in
  eeg|mmg)
    ;;
  *)
    echo "Unsupported channel: ${CHANNEL}. Expected eeg or mmg." >&2
    exit 1
    ;;
esac

CARD_DIR="${CARD_DIR:-combined/${CHANNEL}}"
OUTPUT_DIR="${OUTPUT_DIR:-impacts/${CHANNEL}}"
NAME="${NAME:-${CHANNEL}${MASS}}"

if [[ ! "${MASS}" =~ ^[0-9]+$ ]]; then
  echo "Mass must be an integer: ${MASS}" >&2
  exit 1
fi
if [[ ! "${PARALLEL}" =~ ^[0-9]+$ || "${PARALLEL}" -lt 1 ]]; then
  echo "Parallel must be a positive integer: ${PARALLEL}" >&2
  exit 1
fi
if [[ ! "${R_RANGE}" =~ ^-?[0-9.]+,-?[0-9.]+$ ]]; then
  echo "r range must have the form MIN,MAX: ${R_RANGE}" >&2
  exit 1
fi

abs_dir() {
  local path="$1"
  if [[ ! -d "${path}" ]]; then
    echo "Missing directory: ${path}" >&2
    exit 1
  fi
  (cd "${path}" && pwd -P)
}

mkdir -p "${OUTPUT_DIR}"
CARD_DIR_ABS="$(abs_dir "${CARD_DIR}")"
OUTPUT_DIR_ABS="$(abs_dir "${OUTPUT_DIR}")"
CARD="${CARD_DIR_ABS}/combine_${CHANNEL}_${MASS}.txt"

if [[ ! -f "${CARD}" ]]; then
  echo "Missing combined card: ${CARD}" >&2
  exit 1
fi

WORKSPACE="impacts_${NAME}.root"
JSON="impacts_${NAME}.json"
PLOT_STEM="impacts_${NAME}"

run_cmd() {
  if (( DRY_RUN == 1 )); then
    printf '%q ' "$@"
    printf '\n'
    return
  fi
  "$@"
}

echo "Channel: ${CHANNEL}"
echo "Mass: ${MASS}"
echo "Card: ${CARD}"
echo "Output dir: ${OUTPUT_DIR_ABS}"
echo "Expected signal: ${EXPECT_SIGNAL}"
echo "Toys: ${TOYS}"
echo "r range: ${R_RANGE}"
echo "Parallel fits: ${PARALLEL}"

cd "${OUTPUT_DIR_ABS}"

common_fit_opts=(
  --robustFit "${ROBUST_FIT}"
  -t "${TOYS}"
  --expectSignal "${EXPECT_SIGNAL}"
  --setParameterRanges "r=${R_RANGE}"
  --cminDefaultMinimizerStrategy "${MINIMIZER_STRATEGY}"
)
if (( FREEZE_DISASSOC == 1 )); then
  common_fit_opts+=(--X-rtd MINIMIZER_freezeDisassociatedParams)
fi

run_cmd text2workspace.py "${CARD}" -m "${MASS}" -o "${WORKSPACE}"
run_cmd combineTool.py -M Impacts \
  -d "${WORKSPACE}" \
  -m "${MASS}" \
  --doInitialFit \
  "${common_fit_opts[@]}"
run_cmd combineTool.py -M Impacts \
  -d "${WORKSPACE}" \
  -m "${MASS}" \
  --doFits \
  "${common_fit_opts[@]}" \
  --parallel "${PARALLEL}"
run_cmd combineTool.py -M Impacts \
  -d "${WORKSPACE}" \
  -m "${MASS}" \
  -o "${JSON}"
run_cmd plotImpacts.py \
  -i "${JSON}" \
  -o "${PLOT_STEM}"

if (( DRY_RUN == 0 )); then
  echo "Wrote:"
  echo "  ${OUTPUT_DIR_ABS}/${WORKSPACE}"
  echo "  ${OUTPUT_DIR_ABS}/${JSON}"
  echo "  ${OUTPUT_DIR_ABS}/${PLOT_STEM}.pdf"
  echo "  ${OUTPUT_DIR_ABS}/${PLOT_STEM}.png"
fi
