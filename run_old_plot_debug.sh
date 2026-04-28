#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <Dijet|VV|Atlas> <mass> <injection> [topN] [r_threshold] [old_base_dir]" >&2
  exit 1
fi

MODEL="$1"
MASS="$2"
INJ="$3"
TOPN="${4:-3}"
RTHR="${5:-0.02}"
OLD_BASE="${6:-/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/230614_BiasStudy_fixedMCtoy_1syst/2018e/dijet}"
TOOLS_DIR="/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools"
PLOT_ROOT="/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/plots"

case "${MODEL}" in
  Dijet|dijet)
    MODEL_LABEL="Dijet"
    ;;
  VV|vv)
    MODEL_LABEL="VV"
    ;;
  Atlas|atlas)
    MODEL_LABEL="Atlas"
    ;;
  *)
    echo "Unsupported model: ${MODEL}. Use Dijet, VV or Atlas." >&2
    exit 1
    ;;
esac

TRUTH_LABEL="dijet"
if [[ "${OLD_BASE}" == *"/vv" ]]; then
  TRUTH_LABEL="vv"
elif [[ "${OLD_BASE}" == *"/atlas" ]]; then
  TRUTH_LABEL="atlas"
fi
YEAR_CHAN="18e"
if [[ "${OLD_BASE}" == *"/2017e/"* || "${OLD_BASE}" == *"/2017e" ]]; then
  YEAR_CHAN="17e"
elif [[ "${OLD_BASE}" == *"/2017m/"* || "${OLD_BASE}" == *"/2017m" ]]; then
  YEAR_CHAN="17m"
elif [[ "${OLD_BASE}" == *"/2018m/"* || "${OLD_BASE}" == *"/2018m" ]]; then
  YEAR_CHAN="18m"
fi

mkdir -p "${PLOT_ROOT}"

echo "base     : ${OLD_BASE}"
echo "outdir   : ${PLOT_ROOT}"

WORKSPACE="${OLD_BASE}/workspace18e${MASS}.root"
TOYS="${OLD_BASE}/higgsCombineTest.GenerateOnly.18e${TRUTH_LABEL}2.${INJ}s${MASS}.root"
FITDIAG="${OLD_BASE}/fitDiagnostics18e${TRUTH_LABEL}${INJ}sM${MASS}${MODEL_LABEL}.root"
FITDIAG_ALT="${OLD_BASE}/higgsCombine18e${TRUTH_LABEL}${INJ}sM${MASS}${MODEL_LABEL}.FitDiagnostics.mH120.123456.root"
if [[ ! -f "${FITDIAG}" && -f "${FITDIAG_ALT}" ]]; then
  FITDIAG="${FITDIAG_ALT}"
fi
CARD="${OLD_BASE}/bias-shapes-Mllg-${MASS}.txt"

echo "workspace: ${WORKSPACE}"
echo "toys     : ${TOYS}"
echo "fitdiag  : ${FITDIAG}"
echo "card     : ${CARD}"

root -l -b <<EOF
.L ${TOOLS_DIR}/plot_fit_process.C+
plot_fit_process_topr("${WORKSPACE}","${TOYS}","${FITDIAG}","${CARD}","${PLOT_ROOT}/old_fit_process_${MODEL_LABEL}_${INJ}sM${MASS}",${TOPN},${RTHR});
.q
EOF
