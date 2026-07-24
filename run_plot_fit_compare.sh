#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <setup_dir> <model> <mass> [injection=1] [target_r=<injection>] [n_to_draw=3] [r_threshold=-1e9] [fitdiag_path] [toy_index] [out_prefix]" >&2
  exit 1
fi

SETUP_DIR="$1"
MODEL="$2"
MASS="$3"
INJECTION="${4:-1}"
TARGET_R="${5:-$INJECTION}"
N_TO_DRAW="${6:-3}"
R_THRESHOLD="${7:--1e9}"
EXPLICIT_FITDIAG_PATH="${8:-}"
EXPLICIT_TOY_INDEX="${9:-}"
EXPLICIT_OUT_PREFIX="${10:-}"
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

# Stale ACLiC products can force ROOT to autoload an old symbol table even
# when this wrapper loads the macro interpreted.  Drop only generated cache
# files for this macro before creating comparison plots.
rm -f plot_fit_process_C.so plot_fit_process_C.d plot_fit_process_C_ACLiC_dict_rdict.pcm

shopt -s nullglob

workspace_candidates=(
  "$SETUP_DIR"/workspace18Estar"${MASS}".root
  "$SETUP_DIR"/workspace18Mstar"${MASS}".root
  "$SETUP_DIR"/workspace18e"${MASS}".root
  "$SETUP_DIR"/workspace18m"${MASS}".root
  "$SETUP_DIR"/workspace17Estar"${MASS}".root
  "$SETUP_DIR"/workspace17Mstar"${MASS}".root
)
toy_candidates=(
  "$SETUP_DIR"/toys/*"${INJECTION}s${MASS}.GenerateOnly.mH120."*.root
  "$SETUP_DIR"/toys/*"${INJECTION}s${MASS}.GenerateOnly.mH120.root"
)
fitdiag_candidates=("$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.root" "$SETUP_DIR"/fitdiag/*"${INJECTION}sM${MASS}${MODEL}.FitDiagnostics.mH120.123456.root")
card_candidates=("$SETUP_DIR"/datacards/bias-shapes-Mllg-"${MASS}".txt "$SETUP_DIR"/datacards/bias-shapes-TH1-"${MASS}".txt)

workspace_path="${workspace_candidates[0]:-}"
toy_path="${toy_candidates[0]:-}"
fitdiag_path="${fitdiag_candidates[0]:-}"
card_path="${card_candidates[0]:-}"
out_prefix="$SETUP_DIR/plots/fit_process_${MODEL}_${INJECTION}sM${MASS}_compare"

if [[ -n "$EXPLICIT_FITDIAG_PATH" ]]; then
  if [[ "$EXPLICIT_FITDIAG_PATH" != /* ]]; then
    EXPLICIT_FITDIAG_PATH="$SETUP_DIR/$EXPLICIT_FITDIAG_PATH"
  fi
  fitdiag_path="$EXPLICIT_FITDIAG_PATH"
fi
if [[ -n "$EXPLICIT_OUT_PREFIX" ]]; then
  if [[ "$EXPLICIT_OUT_PREFIX" != /* ]]; then
    EXPLICIT_OUT_PREFIX="$SETUP_DIR/$EXPLICIT_OUT_PREFIX"
  fi
  out_prefix="$EXPLICIT_OUT_PREFIX"
fi
if [[ -n "$EXPLICIT_OUT_PREFIX" && "$out_prefix" != *.png && "$out_prefix" != *.pdf && "$out_prefix" != *.eps ]]; then
  out_prefix="${out_prefix}.png"
fi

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
echo "target_r : $TARGET_R"
echo "n_to_draw: $N_TO_DRAW"
echo "r_thresh : $R_THRESHOLD"
if [[ -n "$EXPLICIT_FITDIAG_PATH" ]]; then
  echo "explicit fitdiag: $EXPLICIT_FITDIAG_PATH"
  echo "explicit toy idx : ${EXPLICIT_TOY_INDEX:-<missing>}"
fi

tmp_root_dir="$(mktemp -d /tmp/run_plot_fit_compare.XXXXXX)"
tmp_root_macro="${tmp_root_dir}/run_plot_fit_compare.C"
cat > "$tmp_root_macro" <<EOF
#include "${SCRIPT_DIR}/plot_fit_process.C"
void run_plot_fit_compare() {
EOF
if [[ -n "$EXPLICIT_FITDIAG_PATH" && -n "$EXPLICIT_TOY_INDEX" ]]; then
  cat >> "$tmp_root_macro" <<EOF
  plot_fit_process_compare(
    "${workspace_path}",
    "${toy_path}",
    "${fitdiag_path}",
    ${EXPLICIT_TOY_INDEX},
    "${card_path}",
    "${out_prefix}",
    std::numeric_limits<double>::quiet_NaN(),
    ${TARGET_R}
  );
}
EOF
else
  cat >> "$tmp_root_macro" <<EOF
  plot_fit_process_compare_topbias(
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
fi
root -l -b -q "$tmp_root_macro"
rm -rf "$tmp_root_dir"
