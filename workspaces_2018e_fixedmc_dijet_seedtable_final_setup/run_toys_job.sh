#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 5 ]]; then
  echo "Usage: $0 <mass> <model> <pdf_index> <expect_signal> <tag>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
PDF_INDEX="$3"
EXPECT_SIGNAL="$4"
TAG="$5"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"
TOYS_DIR="${SCRIPT_DIR}/toys"
CARD="../datacards/bias-shapes-Mllg-${MASS}.txt"
NAME="${TAG}_${MODEL}_${EXPECT_SIGNAL}s${MASS}"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${TOYS_DIR}"
cd "${TOYS_DIR}"

if [[ ! -f "${CARD}" ]]; then
  echo "Missing datacard: ${CARD}" >&2
  exit 1
fi

OUT_PRIMARY="higgsCombine${NAME}.GenerateOnly.mH120.123456.root"
OUT_ALT="higgsCombine${NAME}.GenerateOnly.mH120.root"
if [[ -s "${OUT_PRIMARY}" || -s "${OUT_ALT}" ]]; then
  echo "Skipping existing toys: ${NAME}"
  exit 0
fi

echo "Running: combine ${CARD} -M GenerateOnly --setParameters pdf_index=${PDF_INDEX} --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal ${EXPECT_SIGNAL} --saveToys -n ${NAME}"
combine "${CARD}" -M GenerateOnly --setParameters "pdf_index=${PDF_INDEX}" --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal "${EXPECT_SIGNAL}" --saveToys -n "${NAME}"
