#!/usr/bin/env bash
set -euo pipefail

CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
SIGFIT_DIR=${CMSSW_SRC}/tools/sigfit
BASE_TAG=260710
REFIT_TAG=260710stable_refit
MERGED_TAG=260710stable

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
cmsenv
cd "${SIGFIT_DIR}"

export LLGM_SIGNAL_TREE_DIR=${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}
export LLGM_SIGEFF_DIR=${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}
export LLGM_SIGFIT_OUTPUT_DIR=${LLGM_SIGFIT_OUTPUT_DIR:-${SIGFIT_DIR}}

for f in "${BASE_TAG}"mllg17EstarfitResult.txt \
         "${BASE_TAG}"mllg17MustarfitResult.txt \
         "${BASE_TAG}"mllg18EstarfitResult.txt \
         "${BASE_TAG}"mllg18MustarfitResult.txt; do
  if [[ ! -s "$f" ]]; then
    printf 'Missing base result file: %s\n' "$f" >&2
    exit 1
  fi
done

shopt -s nullglob
existing=("${REFIT_TAG}"mllg*fitResult.txt "${REFIT_TAG}"mllg*fitStatus.txt "${MERGED_TAG}"mllg*fitResult.txt)
if (( ${#existing[@]} > 0 )); then
  printf 'Existing stable refit/merged files found. Move them away before rerun:\n' >&2
  printf '  %s\n' "${existing[@]}" >&2
  exit 1
fi

export LLGM_SIGFIT_TAG=${REFIT_TAG}
export LLGM_SIGFIT_STABLE=1

root -l -b -q \
  -e '.L sigFit_230317_CBGausConv_Mllg.C' \
  -e 'fitgge("1000","Estar","17",800,6050,"false")' \
  -e 'fitgge("1500","Estar","17",1400,6350,"false")' \
  -e 'fitgge("2250","Estar","17",2100,6900,"false")' \
  -e 'fitgge("2500","Estar","17",2200,7200,"false")' \
  -e 'fitgge("3000","Estar","17",2600,7600,"false")' \
  -e 'fitgge("3500","Estar","17",3300,7800,"false")' \
  -e 'fitgge("3750","Estar","17",3500,8000,"false")'

root -l -b -q \
  -e '.L sigFit_230317_CBGausConv_Mllg_17m.C' \
  -e 'fitgge("1500","Mustar","17",1400,6300,"false")' \
  -e 'fitgge("2250","Mustar","17",2100,7000,"false")' \
  -e 'fitgge("3250","Mustar","17",2900,7700,"false")' \
  -e 'fitgge("4000","Mustar","17",3700,8350,"false")' \
  -e 'fitgge("4500","Mustar","17",4300,8800,"false")' \
  -e 'fitgge("5500","Mustar","17",5000,9500,"false")'

root -l -b -q \
  -e '.L sigFit_230317_CBGausConv_Mllg_18e.C' \
  -e 'fitgge("250","Estar","18",250,4550,"false")' \
  -e 'fitgge("1750","Estar","18",1600,6500,"false")' \
  -e 'fitgge("4500","Estar","18",4400,9200,"false")' \
  -e 'fitgge("4750","Estar","18",4600,9650,"false")'

root -l -b -q \
  -e '.L sigFit_230317_CBGausConv_Mllg_18m.C' \
  -e 'fitgge("750","Mustar","18",600,5100,"false")' \
  -e 'fitgge("1250","Mustar","18",1100,6000,"false")' \
  -e 'fitgge("1750","Mustar","18",1600,6650,"false")' \
  -e 'fitgge("2250","Mustar","18",1900,6850,"false")' \
  -e 'fitgge("3000","Mustar","18",2800,8400,"false")' \
  -e 'fitgge("3500","Mustar","18",3300,8600,"false")' \
  -e 'fitgge("4000","Mustar","18",3800,8800,"false")' \
  -e 'fitgge("4500","Mustar","18",4300,9250,"false")' \
  -e 'fitgge("4750","Mustar","18",4400,9650,"false")'

merge_results() {
  local label=$1
  local base="${BASE_TAG}mllg${label}fitResult.txt"
  local refit="${REFIT_TAG}mllg${label}fitResult.txt"
  local merged="${MERGED_TAG}mllg${label}fitResult.txt"

  if [[ ! -s "$refit" ]]; then
    printf 'Missing refit result file: %s\n' "$refit" >&2
    exit 1
  fi

  awk '
    NR == FNR && NF && $1 ~ /^[0-9]+$/ { repl[$1] = $0; next }
    NF && $1 ~ /^[0-9]+$/ {
      if ($1 in repl) print repl[$1];
      else print $0;
    }
  ' "$refit" "$base" > "$merged"
}

merge_results 17Estar
merge_results 17Mustar
merge_results 18Estar
merge_results 18Mustar

for f in "${MERGED_TAG}"mllg17EstarfitResult.txt \
         "${MERGED_TAG}"mllg17MustarfitResult.txt \
         "${MERGED_TAG}"mllg18EstarfitResult.txt \
         "${MERGED_TAG}"mllg18MustarfitResult.txt; do
  printf '%s: ' "$f"
  awk 'NF && $1 ~ /^[0-9]+$/ {n++} END {print n+0 " mass points"}' "$f"
done

printf '\nStable refit status summary:\n'
for f in "${REFIT_TAG}"mllg*fitStatus.txt; do
  printf '%s\n' "$f"
  awk 'NF && $1 ~ /^[0-9]+$/ {printf "  mass=%s status=%s cov=%s edm=%s chi2=%s\n", $1, $4, $5, $6, $7}' "$f"
done

export LLGM_SIGFIT_TAG=${MERGED_TAG}
root -l -b -q sigfitparam_year.C
