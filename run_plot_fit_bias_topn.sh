#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <setup_dir> <model> <mass> [injection=1] [n_to_draw=5] [target_r=<injection>] [r_threshold=-1e9]" >&2
  exit 1
fi

SETUP_DIR="$1"
MODEL="$2"
MASS="$3"
INJECTION="${4:-1}"
N_TO_DRAW="${5:-5}"
TARGET_R="${6:-$INJECTION}"
R_THRESHOLD="${7:--1e9}"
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
toy_candidates=("$SETUP_DIR"/toys/*"${INJECTION}s${MASS}.GenerateOnly.mH120.123456.root")
fitdiag_candidates=("$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.root" "$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.FitDiagnostics.mH120.123456.root")
card_candidates=("$SETUP_DIR"/datacards/bias-shapes-Mllg-"${MASS}".txt "$SETUP_DIR"/datacards/bias-shapes-TH1-"${MASS}".txt)

workspace_path="${workspace_candidates[0]:-}"
toy_path="${toy_candidates[0]:-}"
fitdiag_path="${fitdiag_candidates[0]:-}"
card_path="${card_candidates[0]:-}"
out_prefix="$SETUP_DIR/plots/fit_process_${MODEL}_${INJECTION}sM${MASS}"

if [[ -z "$workspace_path" || -z "$toy_path" || -z "$fitdiag_path" || -z "$card_path" ]]; then
  echo "Could not resolve one or more input files." >&2
  echo "workspace: ${workspace_path:-<missing>}" >&2
  echo "toys     : ${toy_path:-<missing>}" >&2
  echo "fitdiag  : ${fitdiag_path:-<missing>}" >&2
  echo "card     : ${card_path:-<missing>}" >&2
  exit 1
fi

mkdir -p "$SETUP_DIR/plots"

echo "workspace: $workspace_path"
echo "toys     : $toy_path"
echo "fitdiag  : $fitdiag_path"
echo "card     : $card_path"
echo "out_pref : $out_prefix"
echo "n_to_draw: $N_TO_DRAW"
echo "target_r : $TARGET_R"
echo "r_thresh : $R_THRESHOLD"

tmp_root_dir="$(mktemp -d /tmp/run_plot_fit_bias_topn.XXXXXX)"
tmp_root_macro="${tmp_root_dir}/run_plot_fit_bias_topn.C"
cat > "$tmp_root_macro" <<EOF
void plot_fit_process_topbias(const char *workspace_path,
                              const char *toy_file_path,
                              const char *fitdiag_path,
                              double target_r,
                              const char *card_path = "",
                              const char *out_prefix = "fit_process_topbias",
                              int n_to_draw = 3,
                              double r_threshold = -1e9);
void run_plot_fit_bias_topn() {
  gROOT->ProcessLine(".L plot_fit_process.C");
  plot_fit_process_topbias(
    "${workspace_path}",
    "${toy_path}",
    "${fitdiag_path}",
    ${TARGET_R},
    "${card_path}",
    "${out_prefix}",
    ${N_TO_DRAW},
    ${R_THRESHOLD}
  );
}
EOF
root -l -b -q "$tmp_root_macro"
rm -rf "$tmp_root_dir"
