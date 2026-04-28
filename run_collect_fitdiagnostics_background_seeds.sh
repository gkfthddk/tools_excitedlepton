#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <fitdiag_dir> <atlas|vv> [--out FILE] [--fit-result fit_s|fit_b] [--mass MASS ...]" >&2
  exit 1
fi

FITDIAG_DIR="$1"
MODEL="$2"
shift 2

OUT_FILE=""
FIT_RESULT="fit_s"
MASSES=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --out)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --out" >&2
        exit 2
      fi
      OUT_FILE="$2"
      shift 2
      ;;
    --fit-result)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --fit-result" >&2
        exit 2
      fi
      FIT_RESULT="$2"
      shift 2
      ;;
    --mass)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --mass" >&2
        exit 2
      fi
      MASSES+=("$2")
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

if [[ -z "${OUT_FILE}" ]]; then
  YEAR_TAG="$(printf '%s' "${FITDIAG_DIR}" | grep -oE '20[0-9]{2}[em]' | head -n1)"
  if [[ -z "${YEAR_TAG}" ]]; then
    YEAR_TAG="2018e"
  fi
  OUT_FILE="/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/seed_tables/${YEAR_TAG}_dimensionless_background_seeds.tsv"
fi

mkdir -p "$(dirname "${OUT_FILE}")"
TMP_FILE="$(mktemp)"
LIST_FILE="$(mktemp)"
trap 'rm -f "${TMP_FILE}" "${TMP_FILE}.merge" "${LIST_FILE}"' EXIT

cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
source /cvmfs/cms.cern.ch/cmsset_default.sh
eval "$(scramv1 runtime -sh)"

MASS_FILTER=""
if [[ ${#MASSES[@]} -gt 0 ]]; then
  MASS_FILTER="$(IFS=,; printf '%s' "${MASSES[*]}")"
fi

MODEL_TOKEN=""
case "${MODEL,,}" in
  vv) MODEL_TOKEN="VV" ;;
  atlas) MODEL_TOKEN="Atlas" ;;
  *)
    echo "Unsupported model: ${MODEL} (expected atlas or vv)" >&2
    exit 2
    ;;
esac

if [[ ${#MASSES[@]} -gt 0 ]]; then
  for MASS in "${MASSES[@]}"; do
    find "${FITDIAG_DIR}" -maxdepth 1 -type f -name "fitDiagnostics*M${MASS}${MODEL_TOKEN}.root"
  done > "${LIST_FILE}"
else
  find "${FITDIAG_DIR}" -maxdepth 1 -type f -name "fitDiagnostics*M*${MODEL_TOKEN}.root" > "${LIST_FILE}"
fi

root -l -b -q "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/collect_fitdiagnostics_background_seeds.C(\"${FITDIAG_DIR}\",\"${MODEL}\",\"${TMP_FILE}\",\"${FIT_RESULT}\",\"${MASS_FILTER}\",\"${LIST_FILE}\")"

touch "${OUT_FILE}"
awk '
  FNR == NR {
    replace[$1 " " tolower($2)] = 1
    next
  }
  !(($1 " " tolower($2)) in replace) { print }
' "${TMP_FILE}" "${OUT_FILE}" > "${TMP_FILE}.merge"
cat "${TMP_FILE}" >> "${TMP_FILE}.merge"
sort -n -k1,1 -k2,2 "${TMP_FILE}.merge" > "${OUT_FILE}"
