#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: make_combine_cards_1718.sh [options]

Options:
  --channel NAME        Channel tag (default: eeg)
  --input-dir DIR       Directory with y2017<ch>_*.txt and y2018<ch>_*.txt
  --output-dir DIR      Output directory for combine_<ch>_<mass>.txt
  --combine-cards CMD   combineCards.py command (default: combineCards.py)
  --no-correlated       Do not append correlated 2017/2018 systematics
  --decorrelated-background
                        Use year/channel-suffixed background parameters
  --rewrite-workspaces  Rewrite workspace17/18 paths to ../../2017*/../../2018* layout
  -h, --help            Show this help
EOF
}

CHANNEL="eeg"
INPUT_DIR="."
OUTPUT_DIR="."
COMBINE_CARDS="combineCards.py"
ADD_CORRELATED=1
DECORRELATED_BACKGROUND=0
REWRITE_WORKSPACES=0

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
    --combine-cards)
      COMBINE_CARDS="$2"
      shift 2
      ;;
    --no-correlated)
      ADD_CORRELATED=0
      shift 1
      ;;
    --decorrelated-background)
      DECORRELATED_BACKGROUND=1
      shift 1
      ;;
    --rewrite-workspaces)
      REWRITE_WORKSPACES=1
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
files=( "${INPUT_DIR}/y2017${CHANNEL}_"*.txt )
if (( ${#files[@]} == 0 )); then
  echo "No y2017${CHANNEL}_*.txt files found in ${INPUT_DIR}" >&2
  exit 1
fi

masses=()
for f in "${files[@]}"; do
  base=$(basename "${f}")
  mass=${base#y2017${CHANNEL}_}
  mass=${mass%.txt}
  if [[ -f "${INPUT_DIR}/y2018${CHANNEL}_${mass}.txt" ]]; then
    masses+=( "${mass}" )
  fi
done

if (( ${#masses[@]} == 0 )); then
  echo "No matching y2018${CHANNEL}_*.txt files found in ${INPUT_DIR}" >&2
  exit 1
fi

IFS=$'\n' sorted=( $(printf '%s\n' "${masses[@]}" | sort -n) )
unset IFS

for mass in "${sorted[@]}"; do
  "${COMBINE_CARDS}" \
    "y2017=${INPUT_DIR}/y2017${CHANNEL}_${mass}.txt" \
    "y2018=${INPUT_DIR}/y2018${CHANNEL}_${mass}.txt" \
    > "${OUTPUT_DIR}/combine_${CHANNEL}_${mass}.txt"

  if (( ADD_CORRELATED == 1 )); then
    card="${OUTPUT_DIR}/combine_${CHANNEL}_${mass}.txt"
    cat >> "${card}" <<EOF
lumi_cor1718            lnN     1.006       -           1.002        -
EOF

    if (( DECORRELATED_BACKGROUND == 1 )); then
      for year in 2017 2018; do
        suffix="${year}_${CHANNEL}"
        cat >> "${card}" <<EOF
dijet_0_${suffix} flatParam
dijet_1_${suffix} flatParam
vv_0_${suffix}    flatParam
vv_1_${suffix}    flatParam
vv_2_${suffix}    flatParam
atlas_0_${suffix} flatParam
atlas_1_${suffix} flatParam
atlas_2_${suffix} flatParam
pdf_index_${suffix}   discrete
EOF
      done
    else
      cat >> "${card}" <<EOF
dijet_0 flatParam
dijet_1 flatParam
vv_0    flatParam
vv_1    flatParam
vv_2    flatParam
atlas_0 flatParam
atlas_1 flatParam
atlas_2 flatParam
pdf_index   discrete
EOF
    fi

    if [[ "${CHANNEL}" == e* ]]; then
      lep_tag="e"
    else
      lep_tag="m"
    fi
    if (( REWRITE_WORKSPACES == 1 )); then
      sed -i "s/workspace17${lep_tag}/..\\/..\\/2017${lep_tag}\\/workspace17${lep_tag}/g" "${card}"
      sed -i "s/workspace18${lep_tag}/..\\/..\\/2018${lep_tag}\\/workspace18${lep_tag}/g" "${card}"
    fi
    awk '
      /^kmax[[:space:]]+/ {
        if ($2 ~ /^[0-9]+$/) { $2 = $2 + 1 }
      }
      { print }
    ' "${card}" > "${card}.tmp" && mv "${card}.tmp" "${card}"
  fi
done
