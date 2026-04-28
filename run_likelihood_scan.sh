#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  run_likelihood_scan.sh [options]

Description:
  Run a standard Combine 1D likelihood scan of the signal strength r
  and make a -2DeltaNLL vs r plot with plot1DScan.py.

Options:
  -d, --datacard FILE         Input datacard text file or workspace root file.
  -w, --workspace FILE        Existing workspace root file. If omitted and the
                              datacard is a .txt card, text2workspace.py is run.
  -n, --name NAME             Output name tag. Default: scan_r
      --rMin VALUE            Scan lower bound for r. Default: 0
      --rMax VALUE            Scan upper bound for r. Default: 3
      --points N              Number of grid points. Default: 60
      --mass VALUE            Higgs mass label passed to Combine. Default: 125
      --poi NAME              POI to scan. Default: r
      --algo NAME             MultiDimFit algo. Default: grid
      --freeze PATTERN        Comma-separated nuisances/groups to freeze.
      --stat-only             Also run a stat-only scan with all constrained
                              nuisances frozen and overlay it in the plot.
      --stat-freeze PATTERN   Explicit freeze list for stat-only overlay.
                              Default: allConstrainedNuisances
      --plot-y-max VALUE      Y-axis max for plot1DScan.py. Default: 8
      --extra-combine ARGS    Extra arguments appended to combine commands.
      --extra-plot ARGS       Extra arguments appended to plot1DScan.py.
  -h, --help                  Show this help.

Examples:
  run_likelihood_scan.sh -d datacard.txt -n run2_r_scan --rMin 0 --rMax 3 --points 80

  run_likelihood_scan.sh -d datacard.txt -n run2_r_scan --rMin -1 --rMax 4 --points 100 \
    --stat-only
EOF
}

DATACARD=""
WORKSPACE=""
NAME="scan_r"
RMIN="0"
RMAX="3"
POINTS="60"
MASS="125"
POI="r"
ALGO="grid"
FREEZE_PATTERN=""
DO_STAT_ONLY=0
STAT_FREEZE_PATTERN="allConstrainedNuisances"
PLOT_Y_MAX="8"
EXTRA_COMBINE_ARGS=""
EXTRA_PLOT_ARGS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    -d|--datacard)
      DATACARD="$2"
      shift 2
      ;;
    -w|--workspace)
      WORKSPACE="$2"
      shift 2
      ;;
    -n|--name)
      NAME="$2"
      shift 2
      ;;
    --rMin)
      RMIN="$2"
      shift 2
      ;;
    --rMax)
      RMAX="$2"
      shift 2
      ;;
    --points)
      POINTS="$2"
      shift 2
      ;;
    --mass)
      MASS="$2"
      shift 2
      ;;
    --poi)
      POI="$2"
      shift 2
      ;;
    --algo)
      ALGO="$2"
      shift 2
      ;;
    --freeze)
      FREEZE_PATTERN="$2"
      shift 2
      ;;
    --stat-only)
      DO_STAT_ONLY=1
      shift
      ;;
    --stat-freeze)
      STAT_FREEZE_PATTERN="$2"
      shift 2
      ;;
    --plot-y-max)
      PLOT_Y_MAX="$2"
      shift 2
      ;;
    --extra-combine)
      EXTRA_COMBINE_ARGS="$2"
      shift 2
      ;;
    --extra-plot)
      EXTRA_PLOT_ARGS="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "${DATACARD}" ]]; then
  echo "Missing required option: --datacard" >&2
  usage >&2
  exit 2
fi

if ! command -v combine >/dev/null 2>&1; then
  echo "combine not found in PATH. Run cmsenv in a CMSSW area with Combine installed." >&2
  exit 2
fi

if ! command -v plot1DScan.py >/dev/null 2>&1; then
  echo "plot1DScan.py not found in PATH. Make sure HiggsAnalysis/CombinedLimit is in your environment." >&2
  exit 2
fi

if [[ ! -f "${DATACARD}" ]]; then
  echo "Input datacard/workspace not found: ${DATACARD}" >&2
  exit 2
fi

WORKDIR="$(pwd)"

if [[ -z "${WORKSPACE}" ]]; then
  case "${DATACARD}" in
    *.root)
      WORKSPACE="${DATACARD}"
      ;;
    *)
      WORKSPACE="${WORKDIR}/${NAME}.workspace.root"
      echo "Building workspace: ${WORKSPACE}"
      text2workspace.py "${DATACARD}" -m "${MASS}" -o "${WORKSPACE}"
      ;;
  esac
fi

if [[ ! -f "${WORKSPACE}" ]]; then
  echo "Workspace not found: ${WORKSPACE}" >&2
  exit 2
fi

BESTFIT_NAME="${NAME}_bestfit"
SCAN_NAME="${NAME}_full"
STAT_NAME="${NAME}_stat"

BESTFIT_ARGS=(
  -M MultiDimFit
  "${WORKSPACE}"
  -m "${MASS}"
  -P "${POI}"
  --setParameterRanges "${POI}=${RMIN},${RMAX}"
  --cminDefaultMinimizerStrategy 0
  --cminDefaultMinimizerTolerance 0.01
  --X-rtd REMOVE_CONSTANT_ZERO_POINT=1
)

if [[ -n "${FREEZE_PATTERN}" ]]; then
  BESTFIT_ARGS+=(--freezeParameters "${FREEZE_PATTERN}")
fi

echo "Running best fit snapshot for ${POI}"
combine "${BESTFIT_ARGS[@]}" --saveWorkspace --saveFitResult -n ".${BESTFIT_NAME}" ${EXTRA_COMBINE_ARGS}

BESTFIT_FILE="higgsCombine.${BESTFIT_NAME}.MultiDimFit.mH${MASS}.root"
if [[ ! -f "${BESTFIT_FILE}" ]]; then
  echo "Best fit output not found: ${BESTFIT_FILE}" >&2
  exit 2
fi

echo "Running full likelihood scan"
combine -M MultiDimFit \
  -d "${BESTFIT_FILE}" \
  -m "${MASS}" \
  -P "${POI}" \
  --setParameterRanges "${POI}=${RMIN},${RMAX}" \
  --cminDefaultMinimizerStrategy 0 \
  --cminDefaultMinimizerTolerance 0.01 \
  --X-rtd REMOVE_CONSTANT_ZERO_POINT=1 \
  --algo "${ALGO}" \
  --points "${POINTS}" \
  --saveNLL \
  --snapshotName MultiDimFit \
  --skipInitialFit \
  --saveInactivePOI 1 \
  -n ".${SCAN_NAME}" \
  ${EXTRA_COMBINE_ARGS}

FULL_SCAN_FILE="higgsCombine.${SCAN_NAME}.MultiDimFit.mH${MASS}.root"
if [[ ! -f "${FULL_SCAN_FILE}" ]]; then
  echo "Full scan output not found: ${FULL_SCAN_FILE}" >&2
  exit 2
fi

PLOT_CMD=(
  plot1DScan.py
  "${FULL_SCAN_FILE}"
  --main-label "Full uncertainty"
  --POI "${POI}"
  --y-max "${PLOT_Y_MAX}"
  --output "${NAME}"
)

if [[ "${DO_STAT_ONLY}" -eq 1 ]]; then
  echo "Running stat-only likelihood scan"
  combine -M MultiDimFit \
    -d "${BESTFIT_FILE}" \
    -m "${MASS}" \
    -P "${POI}" \
    --setParameterRanges "${POI}=${RMIN},${RMAX}" \
    --cminDefaultMinimizerStrategy 0 \
    --cminDefaultMinimizerTolerance 0.01 \
    --X-rtd REMOVE_CONSTANT_ZERO_POINT=1 \
    --algo "${ALGO}" \
    --points "${POINTS}" \
    --saveNLL \
    --snapshotName MultiDimFit \
    --skipInitialFit \
    --saveInactivePOI 1 \
    --freezeParameters "${STAT_FREEZE_PATTERN}" \
    -n ".${STAT_NAME}" \
    ${EXTRA_COMBINE_ARGS}

  STAT_SCAN_FILE="higgsCombine.${STAT_NAME}.MultiDimFit.mH${MASS}.root"
  if [[ ! -f "${STAT_SCAN_FILE}" ]]; then
    echo "Stat-only scan output not found: ${STAT_SCAN_FILE}" >&2
    exit 2
  fi

  PLOT_CMD+=(--others "${STAT_SCAN_FILE}:Stat-only:2")
fi

if [[ -n "${EXTRA_PLOT_ARGS}" ]]; then
  # shellcheck disable=SC2206
  EXTRA_PLOT_ARRAY=(${EXTRA_PLOT_ARGS})
  PLOT_CMD+=("${EXTRA_PLOT_ARRAY[@]}")
fi

echo "Plotting 1D scan"
"${PLOT_CMD[@]}"

cat <<EOF

Outputs:
  Workspace: ${WORKSPACE}
  Best fit: ${BESTFIT_FILE}
  Full scan: ${FULL_SCAN_FILE}
EOF

if [[ "${DO_STAT_ONLY}" -eq 1 ]]; then
  cat <<EOF
  Stat-only scan: higgsCombine.${STAT_NAME}.MultiDimFit.mH${MASS}.root
EOF
fi

cat <<EOF
  Plot: ${NAME}.pdf and ${NAME}.png
EOF
