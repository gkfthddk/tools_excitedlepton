#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 5 ]]; then
  echo "Usage: $0 <setup_dir> <model> <mass> <injection> <toy_index> [rmin=0] [rmax=3] [points=31]" >&2
  exit 1
fi

SETUP_DIR="$1"
MODEL="$2"
MASS="$3"
INJECTION="$4"
TOY_INDEX="$5"
R_MIN="${6:-0}"
R_MAX="${7:-3}"
POINTS="${8:-31}"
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

workspace_candidates=("$SETUP_DIR"/workspace*"${MASS}".root)
toy_candidates=("$SETUP_DIR"/toys/*"${INJECTION}s${MASS}.GenerateOnly.mH120.123456.root" "$SETUP_DIR"/toys/*"${INJECTION}s${MASS}.root")
fitdiag_candidates=("$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.root" "$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.FitDiagnostics.mH120.123456.root")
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

mkdir -p "$SETUP_DIR/plots"
scan_root="$SETUP_DIR/plots/profile_scan_${MODEL}_M${MASS}_toy${TOY_INDEX}.root"
out_png="$SETUP_DIR/plots/profile_scan_${MODEL}_M${MASS}_toy${TOY_INDEX}.png"

echo "workspace: $workspace_path"
echo "toys     : $toy_path"
echo "fitdiag  : $fitdiag_path"
echo "card     : $card_path"
echo "inj      : $INJECTION"
echo "toy idx  : $TOY_INDEX"
echo "scan root: $scan_root"
echo "out_png  : $out_png"

case "$MODEL" in
  Dijet)
    MODEL_INDEX=0
    FREEZE_LIST="pdf_index,vv_0,vv_1,vv_2,atlas_0,atlas_1,atlas_2"
    ;;
  VV)
    MODEL_INDEX=1
    FREEZE_LIST="pdf_index,dijet_0,dijet_1,atlas_0,atlas_1,atlas_2"
    ;;
  Atlas)
    MODEL_INDEX=2
    FREEZE_LIST="pdf_index,dijet_0,dijet_1,vv_0,vv_1,vv_2"
    ;;
  *)
    echo "Unsupported model '$MODEL'. Expected one of: Dijet, VV, Atlas." >&2
    exit 1
    ;;
esac

combine "$card_path" -M MultiDimFit \
  -D "${toy_path}:toys/toy_${TOY_INDEX}" \
  --redefineSignalPOIs r \
  --setParameters "r=${INJECTION},pdf_index=${MODEL_INDEX}" \
  --setParameterRanges r=${R_MIN},${R_MAX} \
  --freezeParameters "${FREEZE_LIST}" \
  --algo grid \
  --points "${POINTS}" \
  --saveNLL \
  --name "profile_${MODEL}_M${MASS}_toy${TOY_INDEX}"

scan_candidates=(higgsCombineprofile_"${MODEL}"_M"${MASS}"_toy"${TOY_INDEX}".MultiDimFit.mH*.root)
if [[ ${#scan_candidates[@]} -eq 0 ]]; then
  echo "Failed to find MultiDimFit output for profile scan." >&2
  ls -1 higgsCombineprofile_"${MODEL}"_M"${MASS}"_toy"${TOY_INDEX}".MultiDimFit.* 2>/dev/null || true
  exit 1
fi
mv "${scan_candidates[0]}" "$scan_root"

root -l -b -q "plot_profile_scan.C+(\"${scan_root}\",\"${out_png}\",\"Toy ${TOY_INDEX} profile scan\")"
