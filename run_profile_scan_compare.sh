#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 4 ]]; then
  echo "Usage: $0 <setup_dir> <mass> <injection> <toy_index> [rmin=0] [rmax=3] [points=31]" >&2
  exit 1
fi

SETUP_DIR="$1"
MASS="$2"
INJECTION="$3"
TOY_INDEX="$4"
R_MIN="${5:-0}"
R_MAX="${6:-3}"
POINTS="${7:-31}"
CALL_DIR="$(pwd)"

if [[ "$SETUP_DIR" != /* ]]; then
  SETUP_DIR="$CALL_DIR/$SETUP_DIR"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"${SCRIPT_DIR}/run_profile_scan.sh" "$SETUP_DIR" Dijet "$MASS" "$INJECTION" "$TOY_INDEX" "$R_MIN" "$R_MAX" "$POINTS"
"${SCRIPT_DIR}/run_profile_scan.sh" "$SETUP_DIR" VV "$MASS" "$INJECTION" "$TOY_INDEX" "$R_MIN" "$R_MAX" "$POINTS"
"${SCRIPT_DIR}/run_profile_scan.sh" "$SETUP_DIR" Atlas "$MASS" "$INJECTION" "$TOY_INDEX" "$R_MIN" "$R_MAX" "$POINTS"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "$(cd "${SCRIPT_DIR}/../.." && pwd)"
eval "$(scramv1 runtime -sh)"
cd "$SCRIPT_DIR"

root -l -b -q "plot_profile_scan_compare.C+(\"${SETUP_DIR}/plots/profile_scan_Dijet_M${MASS}_toy${TOY_INDEX}.root\",\"${SETUP_DIR}/plots/profile_scan_VV_M${MASS}_toy${TOY_INDEX}.root\",\"${SETUP_DIR}/plots/profile_scan_Atlas_M${MASS}_toy${TOY_INDEX}.root\",\"${SETUP_DIR}/plots/profile_scan_compare_M${MASS}_toy${TOY_INDEX}.png\",\"Toy ${TOY_INDEX} profile scan\")"
