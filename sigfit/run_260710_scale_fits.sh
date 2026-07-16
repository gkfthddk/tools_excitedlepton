#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: run_260710_scale_fits.sh [options]

Options:
  --output-dir DIR       Output directory (default: AN_260710_scale_shift_final)
  --channel NAME         all, eeg, or mmg (default: all)
  --year YEAR            all, 17, or 18 (default: all)
  --variation NAME       all, EGMsu, EGMsd, MUOsu, or MUOsd (default: all)
  --mass MASS            Run one mass point instead of the full grid
  --muon-tree-dir DIR    MUO scale signal-tree directory
  --dry-run              Print ROOT commands without running fits
  -h, --help             Show this help
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"
FINAL_DIR="${SCRIPT_DIR}/AN_260710_sigfit_final/fit_results"
OUTPUT_DIR="${SCRIPT_DIR}/AN_260710_scale_shift_final"
SIGNAL_TREE_DIR="${LLGM_SIGNAL_TREE_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output}"
MUON_SIGNAL_TREE_DIR="${LLGM_MUON_SIGNAL_TREE_DIR:-/pnfs/knu.ac.kr/data/cms/store/user/yulee/bokim_CMSSW/src/Analysis_SignalTree_muonsyst/output}"
SIGEFF_DIR="${LLGM_SIGEFF_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output}"
CHANNEL_FILTER=all
YEAR_FILTER=all
VARIATION_FILTER=all
MASS_FILTER=""
DRY_RUN=0
FAILED=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --output-dir) OUTPUT_DIR="$2"; shift 2 ;;
    --channel) CHANNEL_FILTER="$2"; shift 2 ;;
    --year) YEAR_FILTER="$2"; shift 2 ;;
    --variation) VARIATION_FILTER="$2"; shift 2 ;;
    --mass) MASS_FILTER="$2"; shift 2 ;;
    --muon-tree-dir) MUON_SIGNAL_TREE_DIR="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; usage; exit 2 ;;
  esac
done

case "${CHANNEL_FILTER}" in all|eeg|mmg) ;; *) printf 'Invalid channel: %s\n' "${CHANNEL_FILTER}" >&2; exit 2 ;; esac
case "${YEAR_FILTER}" in all|17|18) ;; *) printf 'Invalid year: %s\n' "${YEAR_FILTER}" >&2; exit 2 ;; esac
case "${VARIATION_FILTER}" in all|EGMsu|EGMsd|MUOsu|MUOsd) ;; *) printf 'Invalid variation: %s\n' "${VARIATION_FILTER}" >&2; exit 2 ;; esac

OUTPUT_DIR="$(realpath -m "${OUTPUT_DIR}")"
PLOT_DIR="${OUTPUT_DIR}/plots"

run_one() {
  local channel=$1
  local year=$2
  local variation=$3
  local star nominal call tree_dir

  if [[ "${CHANNEL_FILTER}" != all && "${CHANNEL_FILTER}" != "${channel}" ]]; then return; fi
  if [[ "${YEAR_FILTER}" != all && "${YEAR_FILTER}" != "${year}" ]]; then return; fi
  if [[ "${VARIATION_FILTER}" != all && "${VARIATION_FILTER}" != "${variation}" ]]; then return; fi
  if [[ "${channel}" == eeg ]]; then star=Estar; else star=Mustar; fi
  tree_dir="${SIGNAL_TREE_DIR}"
  if [[ "${variation}" == MUO* ]]; then tree_dir="${MUON_SIGNAL_TREE_DIR}"; fi
  nominal="${FINAL_DIR}/AN_260710rangefix_finalmllg${year}${star}fitResult.txt"
  if [[ ! -s "${nominal}" ]]; then
    printf 'Missing nominal fit result: %s\n' "${nominal}" >&2
    exit 1
  fi

  call="${SCRIPT_DIR}/fit_signal_scale_final.C+(\"${variation}\",\"${year}\",\"${star}\",\"${nominal}\",\"${OUTPUT_DIR}\",\"${tree_dir}\",\"${SIGEFF_DIR}\",\"${PLOT_DIR}\",\"${MASS_FILTER}\")"
  if (( DRY_RUN == 1 )); then
    printf 'root -l -b -q %q\n' "${call}"
  else
    if ! root -l -b -q "${call}"; then
      printf 'Fit failures recorded for %s %s %s; continuing.\n' \
        "${channel}" "${year}" "${variation}" >&2
      FAILED=1
    fi
  fi
}

if (( DRY_RUN == 0 )); then
  source /cvmfs/cms.cern.ch/cmsset_default.sh
  cd "${CMSSW_SRC}"
  cmsenv
  cd "${TOOLS_DIR}"
  mkdir -p "${OUTPUT_DIR}" "${PLOT_DIR}"
fi

for year in 17 18; do
  run_one eeg "${year}" EGMsu
  run_one eeg "${year}" EGMsd
  run_one mmg "${year}" EGMsu
  run_one mmg "${year}" EGMsd
  run_one mmg "${year}" MUOsu
  run_one mmg "${year}" MUOsd
done

exit "${FAILED}"
