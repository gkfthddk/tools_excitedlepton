#!/usr/bin/env bash
set -euo pipefail

CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
SIGFIT_DIR=${CMSSW_SRC}/tools/sigfit
BASE_TAG=260710
OUT_TAG=260710rangefix_final

cd "${SIGFIT_DIR}"

for f in "${BASE_TAG}"mllg17EstarfitResult.txt \
         "${BASE_TAG}"mllg17MustarfitResult.txt \
         "${BASE_TAG}"mllg18EstarfitResult.txt \
         "${BASE_TAG}"mllg18MustarfitResult.txt; do
  if [[ ! -s "$f" ]]; then
    printf 'Missing base result file: %s\n' "$f" >&2
    exit 1
  fi
done

declare -A repl
repl[17Estar]="
260710rangescan_17Estar1000_r800_6250mllg17EstarfitResult.txt
260710rangescan_17Estar1500_r1400_6150mllg17EstarfitResult.txt
260710rangescan_17Estar2250_r2000_7100mllg17EstarfitResult.txt
260710rangescan_17Estar2500_r2100_7400mllg17EstarfitResult.txt
260710rangescan_17Estar3000_r2600_7800mllg17EstarfitResult.txt
260710rangescan_17Estar3500_r3400_7800mllg17EstarfitResult.txt
260710rangescan_17Estar3750_r3600_8200mllg17EstarfitResult.txt
"
repl[17Mustar]="
260710rangescan_17Mustar1500_r1500_6300mllg17MustarfitResult.txt
260710rangescan_17Mustar2250_r2000_6800mllg17MustarfitResult.txt
260710rangescan_17Mustar3250_r2800_7700mllg17MustarfitResult.txt
260710rangescan_17Mustar4000_r3800_8150mllg17MustarfitResult.txt
260710rangescan_17Mustar4500_r4200_9000mllg17MustarfitResult.txt
260710rangescan_17Mustar5500_r5100_9500mllg17MustarfitResult.txt
"
repl[18Estar]="
260710rangescan_18Estar250_r350_4750mllg18EstarfitResult.txt
260710rangescan_18Estar1750_r1500_6300mllg18EstarfitResult.txt
260710rangescan_18Estar4500_r4400_9000mllg18EstarfitResult.txt
260710rangescan_18Estar4750_r4500_9450mllg18EstarfitResult.txt
"
repl[18Mustar]="
260710rangescan_18Mustar750_r600_5100mllg18MustarfitResult.txt
260710rangescan_18Mustar1250_r1200_6200mllg18MustarfitResult.txt
260710rangescan_18Mustar1750_r1700_6650mllg18MustarfitResult.txt
260710rangescan_18Mustar2250_r1800_7050mllg18MustarfitResult.txt
260710rangescan_18Mustar2750_r2600_8200mllg18MustarfitResult.txt
260710rangescan_18Mustar3000_r2800_8600mllg18MustarfitResult.txt
260710rangescan_18Mustar3500_r3200_8400mllg18MustarfitResult.txt
260710rangescan_18Mustar4000_r3700_8800mllg18MustarfitResult.txt
260710rangescan_18Mustar4500_r4200_9450mllg18MustarfitResult.txt
260710rangescan_18Mustar4750_r4500_9450mllg18MustarfitResult.txt
"

merge_channel() {
  local label=$1
  local base="${BASE_TAG}mllg${label}fitResult.txt"
  local out="${OUT_TAG}mllg${label}fitResult.txt"

  if [[ -e "$out" ]]; then
    printf 'Output already exists, not overwriting: %s\n' "$out" >&2
    exit 1
  fi

  local files=()
  for rf in ${repl[$label]}; do
    if [[ ! -s "$rf" ]]; then
      printf 'Missing replacement result file: %s\n' "$rf" >&2
      exit 1
    fi
    files+=("$rf")
  done

  awk '
    ARGIND < ARGC - 1 && NF && $1 ~ /^[0-9]+$/ { repl[$1] = $0; next }
    ARGIND == ARGC - 1 && NF && $1 ~ /^[0-9]+$/ {
      if ($1 in repl) print repl[$1];
      else print $0;
    }
  ' "${files[@]}" "$base" > "$out"
}

merge_channel 17Estar
merge_channel 17Mustar
merge_channel 18Estar
merge_channel 18Mustar

printf 'Created merged fit-result files:\n'
for f in "${OUT_TAG}"mllg17EstarfitResult.txt \
         "${OUT_TAG}"mllg17MustarfitResult.txt \
         "${OUT_TAG}"mllg18EstarfitResult.txt \
         "${OUT_TAG}"mllg18MustarfitResult.txt; do
  printf '  %s: ' "$f"
  awk 'NF && $1 ~ /^[0-9]+$/ {n++} END {print n+0 " mass points"}' "$f"
done

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
cmsenv
cd "${SIGFIT_DIR}"

export LLGM_SIGFIT_TAG="${OUT_TAG}"
root -l -b -q sigfitparam_year.C

printf '\nParameter plots written to %s_sigfit_parameter_plots\n' "${OUT_TAG}"
