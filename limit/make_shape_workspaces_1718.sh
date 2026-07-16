#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: make_shape_workspaces_1718.sh [options]

Options:
  --channel NAME        Channel tag, eeg or mmg (default: eeg)
  --input-2017 DIR      Directory with nominal workspace17{e,m}<mass>.root
  --input-2018 DIR      Directory with nominal workspace18{e,m}<mass>.root
  --output-2017 DIR     Output directory for shape-nuisance 2017 workspaces
  --output-2018 DIR     Output directory for shape-nuisance 2018 workspaces
  --sigfit-2017 FILE    Optional signal-fit result file for 2017 nominal signal pdf
  --sigfit-2018 FILE    Optional signal-fit result file for 2018 nominal signal pdf
  --shape-syst FILE     signal_shape_systematics.tsv path
  --min-mass N          Minimum mass (default: 250)
  --max-mass N          Maximum mass (default: 6000)
  --step N              Mass step (default: 250)
  -h, --help            Show this help
EOF
}

CHANNEL="eeg"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHAPE_SYST="${LLGM_SIGNAL_SHAPE_SYST:-${SCRIPT_DIR}/signal_shape_systematics.tsv}"
INPUT_2017=""
INPUT_2018=""
OUTPUT_2017=""
OUTPUT_2018=""
SIGFIT_2017=""
SIGFIT_2018=""
MIN_MASS=250
MAX_MASS=6000
STEP=250

while [[ $# -gt 0 ]]; do
  case "$1" in
    --channel)
      CHANNEL="$2"
      shift 2
      ;;
    --input-2017)
      INPUT_2017="$2"
      shift 2
      ;;
    --input-2018)
      INPUT_2018="$2"
      shift 2
      ;;
    --output-2017)
      OUTPUT_2017="$2"
      shift 2
      ;;
    --output-2018)
      OUTPUT_2018="$2"
      shift 2
      ;;
    --sigfit-2017)
      SIGFIT_2017="$2"
      shift 2
      ;;
    --sigfit-2018)
      SIGFIT_2018="$2"
      shift 2
      ;;
    --shape-syst)
      SHAPE_SYST="$2"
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
  eeg)
    LEP_TAG="e"
    INPUT_2017="${INPUT_2017:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017e}"
    INPUT_2018="${INPUT_2018:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018e}"
    ;;
  mmg)
    LEP_TAG="m"
    INPUT_2017="${INPUT_2017:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017m}"
    INPUT_2018="${INPUT_2018:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018m}"
    ;;
  *)
    echo "Unsupported channel: ${CHANNEL}. Expected eeg or mmg." >&2
    exit 1
    ;;
esac

OUTPUT_2017="${OUTPUT_2017:-${SCRIPT_DIR}/shape_workspaces/2017${LEP_TAG}}"
OUTPUT_2018="${OUTPUT_2018:-${SCRIPT_DIR}/shape_workspaces/2018${LEP_TAG}}"
mkdir -p "${OUTPUT_2017}" "${OUTPUT_2018}"

if [[ ! -f "${SHAPE_SYST}" ]]; then
  echo "Missing shape systematic table: ${SHAPE_SYST}" >&2
  exit 1
fi

shape_values() {
  local year="$1"
  local mass="$2"
  awk -v channel="${CHANNEL}" -v year="${year}" -v mass="${mass}" '
    /^[[:space:]]*#/ || NF < 10 { next }
    $1 == channel && $2 == year && int($3) == int(mass) {
      print $4 "," $5 "," $6 "," $7
      found = 1
    }
    END { if (!found) exit 1 }
  ' "${SHAPE_SYST}"
}

fit_values() {
  local fit_file="$1"
  local mass="$2"
  if [[ -z "${fit_file}" ]]; then
    return 1
  fi
  if [[ ! -f "${fit_file}" ]]; then
    echo "Missing signal-fit file: ${fit_file}" >&2
    exit 1
  fi
  awk -v mass="${mass}" '
    /^[[:space:]]*#/ || NF < 12 { next }
    int($1) == int(mass) {
      print $4 "," $6 "," $8 "," $10 "," $12
      found = 1
    }
    END { if (!found) exit 1 }
  ' "${fit_file}"
}

make_one() {
  local year="$1"
  local input_dir="$2"
  local output_dir="$3"
  local mass="$4"
  local fit_file="$5"
  local values params input output
  values="$(shape_values "${year}" "${mass}")" || {
    echo "Missing shape systematic row for ${CHANNEL} ${year} ${mass}" >&2
    exit 1
  }
  params="$(fit_values "${fit_file}" "${mass}")" || params=""
  input="${input_dir}/workspace${year:2:2}${LEP_TAG}${mass}.root"
  output="${output_dir}/workspace${year:2:2}${LEP_TAG}${mass}.root"
  if [[ ! -f "${input}" ]]; then
    echo "Missing input workspace: ${input}" >&2
    exit 1
  fi
  if [[ -n "${params}" ]]; then
    # shellcheck disable=SC2086
    root -l -b -q "${SCRIPT_DIR}/apply_signal_shape_nuisance.C+(\"${input}\",\"${output}\",\"${CHANNEL}\",\"${year}\",${values},${params})"
  else
    # shellcheck disable=SC2086
    root -l -b -q "${SCRIPT_DIR}/apply_signal_shape_nuisance.C+(\"${input}\",\"${output}\",\"${CHANNEL}\",\"${year}\",${values})"
  fi
}

masses="$(
  awk -v channel="${CHANNEL}" -v min="${MIN_MASS}" -v max="${MAX_MASS}" -v step="${STEP}" '
    /^[[:space:]]*#/ || NF < 10 { next }
    $1 == channel {
      mass = int($3)
      if (mass < min || mass > max) next
      if (((mass - min) % step) != 0) next
      seen[mass] = 1
    }
    END {
      for (mass in seen) print mass
    }
  ' "${SHAPE_SYST}" | sort -n
)"

for mass in ${masses}; do
  make_one 2017 "${INPUT_2017}" "${OUTPUT_2017}" "${mass}" "${SIGFIT_2017}"
  make_one 2018 "${INPUT_2018}" "${OUTPUT_2018}" "${mass}" "${SIGFIT_2018}"
done
