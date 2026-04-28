#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <base_dir> <atlas|vv> <mass1> [mass2 ...] [--out FILE]" >&2
  exit 1
fi

BASE_DIR="$1"
MODEL="$2"
shift 2

OUT_FILE=""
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
    *)
      MASSES+=("$1")
      shift
      ;;
  esac
done

if [[ ${#MASSES[@]} -eq 0 ]]; then
  echo "No masses provided" >&2
  exit 2
fi

if [[ -z "${OUT_FILE}" ]]; then
  YEAR_TAG="$(printf '%s' "${BASE_DIR}" | grep -oE '20[0-9]{2}[em]' | head -n1)"
  if [[ -z "${YEAR_TAG}" ]]; then
    YEAR_TAG="2018e"
  fi
  OUT_FILE="/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/seed_tables/${YEAR_TAG}_dimensionless_background_seeds.tsv"
fi

mkdir -p "$(dirname "${OUT_FILE}")"
TMP_FILE="$(mktemp)"
trap 'rm -f "${TMP_FILE}" "${TMP_FILE}.merge"' EXIT

cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
source /cvmfs/cms.cern.ch/cmsset_default.sh
eval "$(scramv1 runtime -sh)"

for MASS in "${MASSES[@]}"; do
  WORKSPACE_PATH="${BASE_DIR}/workspace18e${MASS}.root"
  if [[ ! -f "${WORKSPACE_PATH}" ]]; then
    echo "Skip ${MASS}: missing ${WORKSPACE_PATH}" >&2
    continue
  fi
  echo "Refitting ${MODEL} from ${WORKSPACE_PATH}"
  root -l -b -q "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/refit_dimensionless_background_seeds.C(\"${WORKSPACE_PATH}\",\"${MODEL}\",\"mllg\",\"${TMP_FILE}\")"
done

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
