#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"
MASS="${1:-4000}"
EXPECT_SIGNAL="${2:-0}"

ROOT_MACRO="scripts/makeRooMultiPdfWorkspace_18Estar${MASS}.C"
CARD="datacards/bias-shapes-Mllg-${MASS}.txt"
if [[ ! -f "${ROOT_MACRO}" ]]; then
  echo "Missing workspace macro: ${ROOT_MACRO}" >&2
  exit 1
fi
if [[ ! -f "${CARD}" ]]; then
  echo "Missing datacard: ${CARD}" >&2
  exit 1
fi

echo "[1/3] Building workspace for mass ${MASS}"
root -l -b -q "${ROOT_MACRO}"

mkdir -p toys fitdiag
cd toys
echo "[2/3] Generating toys"
combine ../${CARD} -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal "${EXPECT_SIGNAL}" --saveToys -n 18e_dijet_${EXPECT_SIGNAL}s${MASS}
cd ../fitdiag
TOYS_FILE="../toys/higgsCombine18e_dijet_${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.123456.root"
if [[ ! -f "${TOYS_FILE}" ]]; then
  ALT_TOYS="../toys/higgsCombine18e_dijet_${EXPECT_SIGNAL}s${MASS}.GenerateOnly.mH120.root"
  TOYS_FILE="${ALT_TOYS}"
fi
echo "[3/3] Running FitDiagnostics"
combine ../${CARD} -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet${EXPECT_SIGNAL}sM${MASS}Envelope 2>&1 | tee fit_envelope_debug.log
combine ../${CARD} -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet${EXPECT_SIGNAL}sM${MASS}Dijet 2>&1 | tee fit_dijet_debug.log
combine ../${CARD} -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet${EXPECT_SIGNAL}sM${MASS}VV 2>&1 | tee fit_vv_debug.log
combine ../${CARD} -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet${EXPECT_SIGNAL}sM${MASS}Atlas 2>&1 | tee fit_atlas_debug.log
root -l <<EOF
.L ${SCRIPT_DIR}/../compare_fitdiag_shapes.C
compare_fitdiag_shapes("fitDiagnostics18edijet${EXPECT_SIGNAL}sM${MASS}Dijet.root", "fitDiagnostics18edijet${EXPECT_SIGNAL}sM${MASS}VV.root", "fitDiagnostics18edijet${EXPECT_SIGNAL}sM${MASS}Atlas.root", "Dijet", "VV", "Atlas", "compare_18edijet${EXPECT_SIGNAL}sM${MASS}.png", "fitDiagnostics18edijet${EXPECT_SIGNAL}sM${MASS}Envelope.root", "Envelope");
.q
EOF
