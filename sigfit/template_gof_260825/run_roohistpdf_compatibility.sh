#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd "${script_dir}/../.." && pwd)
tag=${1:-focused_v1}
base=limit/AN260710_limit_20260710
out="sigfit/template_gof_260825/compatibility_runs/${tag}"
mkdir -p "$out"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "$tools_dir"
export MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
mkdir -p "$MPLCONFIGDIR"

for mass in 250 1000; do
  python3 sigfit/template_gof_260825/build_roohistpdf_compatibility.py \
    --label 18Estar \
    --mass "$mass" \
    --source-workspace "$base/shape_workspaces_v5/2018e/workspace18e${mass}.root" \
    --source-card "$base/cards_v5/eeg/y2018eeg_${mass}.txt" \
    --output-dir "$out" \
    >"$out/build_18Estar_m${mass}.log" 2>&1
done

echo "Built RooHistPdf compatibility workspaces under $out"
