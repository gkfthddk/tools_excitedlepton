#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 4 ]]; then
  echo "Usage: $0 <setup_dir> <model> <mass> <expect_signal> [num_toys=100] [rmin_override]" >&2
  echo "Example: $0 workspaces_2018e_fixedmc_vv_signal_old_test2 Atlas 250 0" >&2
  exit 1
fi

SETUP_DIR="$1"
MODEL="$2"
MASS="$3"
EXPECT_SIGNAL="$4"
NUM_TOYS="${5:-100}"
RMIN_OVERRIDE="${6:-}"
CALL_DIR="$(pwd)"

if [[ ! -d "$SETUP_DIR" ]]; then
  if [[ "$SETUP_DIR" != /* ]]; then
    SETUP_DIR="$CALL_DIR/$SETUP_DIR"
  fi
fi

if [[ ! -d "$SETUP_DIR" ]]; then
  echo "Setup directory not found: $SETUP_DIR" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "$CMSSW_SRC"
eval "$(scramv1 runtime -sh)"
cd "$SCRIPT_DIR"

shopt -s nullglob

workspace_candidates=(
  "$SETUP_DIR"/workspace18Estar"${MASS}".root
  "$SETUP_DIR"/workspace18Mstar"${MASS}".root
  "$SETUP_DIR"/workspace18e"${MASS}".root
  "$SETUP_DIR"/workspace18m"${MASS}".root
  "$SETUP_DIR"/workspace17Estar"${MASS}".root
  "$SETUP_DIR"/workspace17Mstar"${MASS}".root
)
toy_candidates=("$SETUP_DIR"/toys/*"${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.123456.root" "$SETUP_DIR"/toys/*"${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.root")
fitdiag_candidates=("$SETUP_DIR"/fitdiag/*"${EXPECT_SIGNAL}sM${MASS}${MODEL}.root" "$SETUP_DIR"/fitdiag/*"${EXPECT_SIGNAL}sM${MASS}${MODEL}.FitDiagnostics.mH120.123456.root")
card_candidates=("$SETUP_DIR"/datacards/bias-shapes-Mllg-"${MASS}".txt "$SETUP_DIR"/datacards/bias-shapes-TH1-"${MASS}".txt)

workspace_path="${workspace_candidates[0]:-}"
toy_path="${toy_candidates[0]:-}"
fitdiag_path="${fitdiag_candidates[0]:-}"
card_path="${card_candidates[0]:-}"

if [[ -z "$workspace_path" || -z "$toy_path" || -z "$fitdiag_path" || -z "$card_path" ]]; then
  echo "Could not resolve one or more input files." >&2
  echo "workspace: ${workspace_path:-<missing>}" >&2
  echo "toys     : ${toy_path:-<missing>}" >&2
  echo "fitdiag  : ${fitdiag_path:-<missing>}" >&2
  echo "card     : ${card_path:-<missing>}" >&2
  exit 1
fi

case "$MODEL" in
  Dijet) MODEL_INDEX=0 ;;
  VV) MODEL_INDEX=1 ;;
  Atlas) MODEL_INDEX=2 ;;
  Dijet3) MODEL_INDEX=3 ;;
  *)
    echo "Unsupported model '$MODEL'. Expected one of: Dijet, VV, Atlas, Dijet3." >&2
    exit 1
    ;;
esac

if [[ -n "$RMIN_OVERRIDE" ]]; then
  RMIN="$RMIN_OVERRIDE"
elif [[ "$EXPECT_SIGNAL" == "0" ]]; then
  RMIN=0
elif [[ "$MASS" == "250" ]]; then
  RMIN=-2
else
  RMIN=-5
fi

FITDIAG_LOG="$SETUP_DIR/fitdiag/fitdiag_retry_${MODEL}_${EXPECT_SIGNAL}sM${MASS}.log"

mkdir -p "$SETUP_DIR/fitdiag"

echo "workspace: $workspace_path"
echo "toys     : $toy_path"
echo "fitdiag  : $fitdiag_path"
echo "card     : $card_path"
echo "model    : $MODEL (index $MODEL_INDEX)"
echo "rmin     : $RMIN"
echo "num_toys : $NUM_TOYS"
echo "log      : $FITDIAG_LOG"

rm -f "$FITDIAG_LOG"

combine "$card_path" -M FitDiagnostics \
  --setParameters "r=0,pdf_index=${MODEL_INDEX}" \
  --toysFile "$toy_path" \
  -t "$NUM_TOYS" \
  --rMin "$RMIN" --rMax 10 \
  --freezeParameters pdf_index \
  --cminPreFit 1 \
  --robustFit 0 \
  --cminDefaultMinimizerStrategy=0 \
  --cminFallbackAlgo Minuit2,Simplex,0:0.1 \
  --X-rtd MINIMIZER_freezeDisassociatedParams \
  -n "retry_${MODEL}_${EXPECT_SIGNAL}sM${MASS}" \
  > "$FITDIAG_LOG" 2>&1

echo "Done. Log: $FITDIAG_LOG"
