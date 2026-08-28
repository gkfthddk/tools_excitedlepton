#!/usr/bin/env bash
set -euo pipefail

if (( $# > 2 )); then
  printf 'Usage: %s [run-tag] [mass]\n' "$0" >&2
  exit 2
fi

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd "${script_dir}/../.." && pwd)
tag=${1:-stage1_m250}
mass=${2:-250}
if [[ ! "$mass" =~ ^[0-9]+$ ]]; then
  printf 'Mass must be an integer: %s\n' "$mass" >&2
  exit 2
fi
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
  --mass "$mass" \
  --rho 1.0 \
  --source-workspace \
    "limit/AN260710_limit_20260710/shape_workspaces_v5/2018e/workspace18e${mass}.root" \
  --source-card "limit/AN260710_limit_20260710/cards_v5/eeg/y2018eeg_${mass}.txt" \
  --output-dir "$out" \
  >"$out/build.log" 2>&1

text2workspace.py "$out/card_18Estar_m${mass}_rookeyspdf.txt" \
  -o "$out/combined_18Estar_m${mass}_rookeyspdf.root" \
  >"$out/text2workspace.log" 2>&1

printf 'Completed KDE stage 1: %s\n' "$out"
