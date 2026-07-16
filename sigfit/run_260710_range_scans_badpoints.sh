#!/usr/bin/env bash
set -euo pipefail

SIGFIT_DIR=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/sigfit
cd "${SIGFIT_DIR}"

if [[ ! -x ./scan_sigfit_range_point.sh ]]; then
  printf 'Missing executable helper: %s/scan_sigfit_range_point.sh\n' "${SIGFIT_DIR}" >&2
  exit 1
fi

# Default is the small 3x3 range scan. Override these before running if needed.
export RMIN_SHIFTS="${RMIN_SHIFTS:--100 0 100}"
export RMAX_SHIFTS="${RMAX_SHIFTS:--200 0 200}"

# MODE=priority scans only the most visibly unstable points first.
# MODE=all scans the full current bad-point list.
mode="${MODE:-priority}"

case "$mode" in
  priority)
    points=(
      "17 Estar 1500 1400 6350"
      "18 Mustar 1750 1600 6650"
      "18 Mustar 2250 1900 6850"
      "18 Mustar 4000 3800 8800"
      "17 Mustar 4500 4300 8800"
    )
    ;;
  all)
    points=(
      "17 Estar 1000 800 6050"
      "17 Estar 1500 1400 6350"
      "17 Estar 2250 2100 6900"
      "17 Estar 2500 2200 7200"
      "17 Estar 3000 2600 7600"
      "17 Estar 3500 3300 7800"
      "17 Estar 3750 3500 8000"
      "17 Mustar 1500 1400 6300"
      "17 Mustar 2250 2100 7000"
      "17 Mustar 3250 2900 7700"
      "17 Mustar 4000 3700 8350"
      "17 Mustar 4500 4300 8800"
      "17 Mustar 5500 5000 9500"
      "18 Estar 250 250 4550"
      "18 Estar 1750 1600 6500"
      "18 Estar 4500 4400 9200"
      "18 Estar 4750 4600 9650"
      "18 Mustar 750 600 5100"
      "18 Mustar 1250 1100 6000"
      "18 Mustar 1750 1600 6650"
      "18 Mustar 2250 1900 6850"
      "18 Mustar 3000 2800 8400"
      "18 Mustar 3500 3300 8600"
      "18 Mustar 4000 3800 8800"
      "18 Mustar 4500 4300 9250"
      "18 Mustar 4750 4400 9650"
    )
    ;;
  *)
    printf 'Unsupported MODE=%s. Use MODE=priority or MODE=all.\n' "$mode" >&2
    exit 2
    ;;
esac

printf 'Range scan mode: %s\n' "$mode"
printf 'RMIN_SHIFTS: %s\n' "$RMIN_SHIFTS"
printf 'RMAX_SHIFTS: %s\n\n' "$RMAX_SHIFTS"

for point in "${points[@]}"; do
  read -r year channel mass rmin rmax <<< "$point"
  tag="260710rangescan_${year}${channel}${mass}"
  summary="${tag}_summary.tsv"

  if [[ -s "$summary" ]]; then
    printf 'Skipping existing summary: %s\n' "$summary"
    continue
  fi

  printf '\n=== Scanning %s %s mass %s base range [%s, %s] ===\n' \
    "$year" "$channel" "$mass" "$rmin" "$rmax"
  ./scan_sigfit_range_point.sh "$year" "$channel" "$mass" "$rmin" "$rmax" "$tag"
done

printf '\n=== Best candidates from generated summaries ===\n'
shopt -s nullglob
summaries=(260710rangescan_*_summary.tsv)
if (( ${#summaries[@]} == 0 )); then
  printf 'No range-scan summaries found.\n'
  exit 0
fi

for f in "${summaries[@]}"; do
  printf '\n### %s\n' "$f"
  {
    head -n 1 "$f"
    tail -n +2 "$f" | sort -t $'\t' -k5,5n -k6,6nr -k7,7g -k8,8g | head -5
  } | column -t -s $'\t'
done
