#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 6 ]]; then
  echo "Usage: $0 <mass> <model> <expect_signal> <tag> <set_param> <label>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
EXPECT_SIGNAL="$3"
TAG="$4"
SET_PARAM="$5"
LABEL="$6"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"
FITDIAG_DIR="${SCRIPT_DIR}/fitdiag"
CARD="../datacards/bias-shapes-Mllg-${MASS}.txt"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${FITDIAG_DIR}"
cd "${FITDIAG_DIR}"

TOYS_FILE="../toys/higgsCombine${TAG}_${MODEL}_${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.123456.root"
ALT_TOYS="../toys/higgsCombine${TAG}_${MODEL}_${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.root"
if [[ -f "${TOYS_FILE}" ]]; then
  :
elif [[ -f "${ALT_TOYS}" ]]; then
  TOYS_FILE="${ALT_TOYS}"
else
  echo "Missing toys for ${TAG}_${MODEL}_${EXPECT_SIGNAL}s${MASS}" >&2
  exit 1
fi

RMIN=0
if [[ "0" == "1" && "${EXPECT_SIGNAL}" == "0" ]]; then
  RMIN=0
fi

BASE="${TAG}${MODEL}${EXPECT_SIGNAL}sM${MASS}"
FITDIAG_OUT="${FITDIAG_DIR}/fitDiagnostics${BASE}${LABEL}.root"
if [[ -s "${FITDIAG_OUT}" ]]; then
  echo "Skipping existing fitDiagnostics: ${FITDIAG_OUT}"
  exit 0
fi
FULL_SET_PARAM="r=0,${SET_PARAM}"
FREEZE_ARGS="--freezeParameters pdf_index"
echo "Running: combine ${CARD} -M FitDiagnostics --setParameters ${FULL_SET_PARAM} --toysFile ${TOYS_FILE} -t 100 --rMin ${RMIN} --rMax 10 ${FREEZE_ARGS} --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n ${BASE}${LABEL}"
combine "${CARD}" -M FitDiagnostics --setParameters "${FULL_SET_PARAM}" --toysFile "${TOYS_FILE}" -t 100 --rMin "${RMIN}" --rMax 10 ${FREEZE_ARGS} --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n "${BASE}${LABEL}"
