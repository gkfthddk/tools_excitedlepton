#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: run_all_draw.sh [options]

Options:
  --input-dir DIR   Directory with tuneP_<year><region>_<sample>_<channel>.root
  --output-dir DIR  Output directory for PNGs
  --make-panels     Also build AN 3x3 kinematic and 2x2 mass panels
  -h, --help        Show this help
EOF
}

INPUT_DIR="${LLGM_DRAW_INPUT_DIR:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_drawSR/output}"
OUTPUT_DIR="${LLGM_DRAW_OUTPUT_DIR:-plots}"
MAKE_PANELS=0

if [[ -z "${MPLCONFIGDIR:-}" ]]; then
  MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
  export MPLCONFIGDIR
fi
mkdir -p "${MPLCONFIGDIR}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --input-dir)
      INPUT_DIR="$2"
      shift 2
      ;;
    --output-dir)
      OUTPUT_DIR="$2"
      shift 2
      ;;
    --make-panels)
      MAKE_PANELS=1
      shift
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

python "$(dirname "$0")/draw.py" --input-dir "${INPUT_DIR}" --output-dir "${OUTPUT_DIR}"

if [[ "${MAKE_PANELS}" -eq 1 ]]; then
  python "$(dirname "$0")/make_kinematic_panels.py" --plot-dir "${OUTPUT_DIR}"
  python "$(dirname "$0")/make_mass_panels.py" --plot-dir "${OUTPUT_DIR}"
fi
