#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd "${script_dir}/../.." && pwd)
tag=${1:-scaleaware_m250}
out="${script_dir}/runs/${tag}"
if [[ -e "$out" ]]; then
  printf 'Run directory already exists: %s\n' "$out" >&2
  exit 1
fi
mkdir -p "$out"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "$tools_dir"
export MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
mkdir -p "$MPLCONFIGDIR"

python3 "${script_dir}/build_rookeyspdf_compatibility.py" \
  --label 18Estar \
  --mass 250 \
  --rho 1.0 \
  --scale-aware \
  --source-workspace \
    limit/AN260710_limit_20260710/shape_workspaces_v5/2018e/workspace18e250.root \
  --source-card limit/AN260710_limit_20260710/cards_v5/eeg/y2018eeg_250.txt \
  --output-dir "$out" \
  >"$out/build.log" 2>&1

python3 "${script_dir}/validate_scale_response.py" \
  --workspace "$out/workspace_18Estar_m250_rookeyspdf_scaleaware.root" \
  --nuisance egm_scale_2018 \
  --output-prefix "$out/egm_scale_response" \
  >"$out/response.log" 2>&1

text2workspace.py "$out/card_18Estar_m250_rookeyspdf_scaleaware.txt" \
  -o "$out/combined_18Estar_m250_rookeyspdf_scaleaware.root" \
  >"$out/text2workspace.log" 2>&1

printf 'Completed scale-aware KDE response: %s\n' "$out"
