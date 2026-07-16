#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "${SCRIPT_DIR}"

FIT_DIR=${FIT_DIR:-AN231220_fit_result}
PAR_DIR=${PAR_DIR:-260710_sigfit_parameter_plots}
PAR_TAG=${PAR_TAG:-260710}
OUT_DIR=${OUT_DIR:-AN_multipanel_plots}

mkdir -p "${OUT_DIR}"

require_files() {
  local missing=0
  for f in "$@"; do
    if [[ ! -s "$f" ]]; then
      printf 'Missing input: %s\n' "$f" >&2
      missing=1
    fi
  done
  return "$missing"
}

make_fig13_year() {
  local year=$1
  local masses=(1000 2000 3000 4000 5000)
  local inputs=()
  local mass channel match

  for channel in Estar Mustar; do
    for mass in "${masses[@]}"; do
      match=$(find "${FIT_DIR}" -maxdepth 1 -type f -name "Mllg_${year}${channel}${mass}_fitRange_*_logfalse.png" | sort | head -n 1)
      inputs+=("${match}")
    done
  done

  require_files "${inputs[@]}"
  montage "${inputs[@]}" \
    -tile 5x2 \
    -geometry 420x490+8+8 \
    -background white \
    -bordercolor white \
    "${OUT_DIR}/fig13_like_signal_fit_${year}.png"
}

make_fig13_channel() {
  local year=$1
  local channel=$2
  local masses=(1000 2000 3000 4000 5000)
  local inputs=()
  local mass match

  for mass in "${masses[@]}"; do
    match=$(find "${FIT_DIR}" -maxdepth 1 -type f -name "Mllg_${year}${channel}${mass}_fitRange_*_logfalse.png" | sort | head -n 1)
    inputs+=("${match}")
  done

  require_files "${inputs[@]}"
  montage "${inputs[@]}" \
    -tile 5x1 \
    -geometry 420x490+8+8 \
    -background white \
    -bordercolor white \
    "${OUT_DIR}/fig13_like_signal_fit_${year}_${channel}.png"
}

make_fig14_year() {
  local year=$1
  local inputs=(
    "${PAR_DIR}/${PAR_TAG}_SigFitParMean_${PAR_TAG}mllg${year}EstarfitResult.png"
    "${PAR_DIR}/${PAR_TAG}_SigFitParSigma_${PAR_TAG}mllg${year}EstarfitResult.png"
    "${PAR_DIR}/${PAR_TAG}_SigFitParN_${PAR_TAG}mllg${year}EstarfitResult.png"
    "${PAR_DIR}/${PAR_TAG}_SigFitParAlpha_${PAR_TAG}mllg${year}EstarfitResult.png"
    "${PAR_DIR}/${PAR_TAG}_SigFitParSg_${PAR_TAG}mllg${year}EstarfitResult.png"
  )

  require_files "${inputs[@]}"
  montage "${inputs[@]}" \
    -tile 3x2 \
    -geometry 520x488+10+10 \
    -background white \
    -bordercolor white \
    "${OUT_DIR}/fig14_like_signal_fit_parameters_${year}.png"
}

make_fig13_year 17
make_fig13_year 18
make_fig13_channel 17 Estar
make_fig13_channel 17 Mustar
make_fig13_channel 18 Estar
make_fig13_channel 18 Mustar
make_fig14_year 17
make_fig14_year 18

printf 'Created multi-panel plots in %s:\n' "${OUT_DIR}"
find "${OUT_DIR}" -maxdepth 1 -type f -name '*.png' | sort
