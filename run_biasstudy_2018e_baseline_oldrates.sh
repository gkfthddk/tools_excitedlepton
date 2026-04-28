#!/usr/bin/env bash
set -euo pipefail

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"

OUTDIR="${1:-workspaces_2018e_fixedmc_dijet_baseline_oldrates}"
NTOYS="${NTOYS:-100}"

if [[ -e "${TOOLS_DIR}/${OUTDIR}" ]]; then
  echo "Output directory already exists: ${TOOLS_DIR}/${OUTDIR}" >&2
  echo "Pass a different output directory as the first argument." >&2
  exit 1
fi

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${TOOLS_DIR}"

python make_bias_setup.py \
  --year 2018 \
  --channel e \
  --workspace-mode fixedmc \
  --fixedmc-baseline \
  --fixedmc-debug-systematics \
  --fixedmc-debug-bins 8750 \
  --fixedmc-signal-model analysis \
  --fixedmc-signal-rate-mode constant \
  --fixedmc-signal-constant 1.0 \
  --fixedmc-use-old-fixedparam-rates \
  --num-toys "${NTOYS}" \
  --out-dir "${OUTDIR}"

cd "${TOOLS_DIR}/${OUTDIR}"
bash make_workspaces.sh
bash run_toys.sh
bash run_fitdiag.sh
bash make_pull_hists.sh
bash plot_median_pull.sh

echo "Done: ${TOOLS_DIR}/${OUTDIR}"
