#!/usr/bin/env bash
set -euo pipefail

if (( $# < 5 || $# > 6 )); then
  cat >&2 <<'USAGE'
Usage:
  ./scan_sigfit_range_point.sh <year> <channel> <mass> <base_min> <base_max> [tag]

Example:
  ./scan_sigfit_range_point.sh 17 Estar 1500 1400 6350

Environment overrides:
  RMIN_SHIFTS="-200 -100 0 100 200"
  RMAX_SHIFTS="-400 -200 0 200 400"
USAGE
  exit 2
fi

year=$1
channel=$2
mass=$3
base_min=$4
base_max=$5
tag=${6:-260710rangescan_${year}${channel}${mass}}

CMSSW_SRC=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
SIGFIT_DIR=${CMSSW_SRC}/tools/sigfit

case "${year}_${channel}" in
  17_Estar) macro=sigFit_230317_CBGausConv_Mllg.C ;;
  17_Mustar) macro=sigFit_230317_CBGausConv_Mllg_17m.C ;;
  18_Estar) macro=sigFit_230317_CBGausConv_Mllg_18e.C ;;
  18_Mustar) macro=sigFit_230317_CBGausConv_Mllg_18m.C ;;
  *)
    printf 'Unsupported year/channel: %s %s\n' "$year" "$channel" >&2
    exit 2
    ;;
esac

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
cmsenv
cd "${SIGFIT_DIR}"

export LLGM_SIGNAL_TREE_DIR=${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}
export LLGM_SIGEFF_DIR=${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}
export LLGM_SIGFIT_OUTPUT_DIR=${LLGM_SIGFIT_OUTPUT_DIR:-${SIGFIT_DIR}}

read -r -a rmin_shifts <<< "${RMIN_SHIFTS:--200 -100 0 100 200}"
read -r -a rmax_shifts <<< "${RMAX_SHIFTS:--400 -200 0 200 400}"

summary="${tag}_summary.tsv"
if [[ -e "$summary" ]]; then
  printf 'Existing summary found: %s\n' "$summary" >&2
  exit 1
fi

printf 'tag\tmass\trmin\trmax\tstatus\tcov\tedm\tchi2\tnll\n' > "$summary"

for dmin in "${rmin_shifts[@]}"; do
  for dmax in "${rmax_shifts[@]}"; do
    rmin=$((base_min + dmin))
    rmax=$((base_max + dmax))
    if (( rmin < 250 || rmax <= rmin + 1000 )); then
      continue
    fi

    run_tag="${tag}_r${rmin}_${rmax}"
    if compgen -G "${run_tag}mllg${year}${channel}fitResult.txt" > /dev/null; then
      printf 'Skipping existing tag %s\n' "$run_tag"
      continue
    fi

    printf 'Scanning %s %s mass %s range [%s, %s]\n' "$year" "$channel" "$mass" "$rmin" "$rmax"
    env LLGM_SIGFIT_TAG="$run_tag" root -l -b -q \
      -e ".L ${macro}" \
      -e "fitgge(\"${mass}\",\"${channel}\",\"${year}\",${rmin},${rmax},\"false\")" >/tmp/"${run_tag}".log 2>&1

    status_file="${run_tag}mllg${year}${channel}fitStatus.txt"
    if [[ -s "$status_file" ]]; then
      awk -v tag="$run_tag" 'NF && $1 ~ /^[0-9]+$/ {
        printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n", tag, $1, $2, $3, $4, $5, $6, $7, $8
      }' "$status_file" >> "$summary"
    else
      printf '%s\t%s\t%s\t%s\t999\t-1\t999999\t999999\t999999\n' "$run_tag" "$mass" "$rmin" "$rmax" >> "$summary"
    fi
  done
done

printf '\nBest candidates in %s:\n' "$summary"
{
  head -n 1 "$summary"
  tail -n +2 "$summary" | sort -t $'\t' -k5,5n -k6,6nr -k7,7g -k8,8g | head -10
} | column -t -s $'\t'
