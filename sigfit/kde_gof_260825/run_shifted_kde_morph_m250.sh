#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tools_dir="$(cd "${script_dir}/../.." && pwd)"
tag=${1:-kdemorph_m250}
out="${script_dir}/runs/${tag}"
if [[ -e "${out}" ]]; then
  printf 'Run directory already exists: %s\n' "${out}" >&2
  exit 1
fi
mkdir -p "${out}"

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "${tools_dir}"
export MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
mkdir -p "${MPLCONFIGDIR}"

python3 "${script_dir}/build_shifted_kde_morph.py" \
  --source-workspace \
    limit/AN260710_limit_20260710/shape_workspaces_v5/2018e/workspace18e250.root \
  --source-card limit/AN260710_limit_20260710/cards_v5/eeg/y2018eeg_250.txt \
  --signal-tree \
    /u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output/Official2018ULEstar_m250.root \
  --output-dir "${out}" \
  --rho 1.0 \
  >"${out}/build.log" 2>&1

text2workspace.py "${out}/card_18Estar_m250_kdemorph.txt" \
  -o "${out}/combined_18Estar_m250_kdemorph.root" \
  >"${out}/text2workspace.log" 2>&1
text2workspace.py "${out}/card_18Estar_m250_analytic_control.txt" \
  -o "${out}/combined_18Estar_m250_analytic_control.root" \
  >"${out}/text2workspace_control.log" 2>&1

cd "${out}"
combine -M FitDiagnostics combined_18Estar_m250_kdemorph.root \
  -n _kdemorph_m250 -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >fitdiagnostics_kdemorph_m250.log 2>&1
combine -M FitDiagnostics combined_18Estar_m250_analytic_control.root \
  -n _control_m250 -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >fitdiagnostics_control_m250.log 2>&1

cd "${tools_dir}"
python3 "${script_dir}/summarize_kdemorph_ab.py" \
  --run-dir "${out}" \
  >"${out}/combine_ab_summary.log" 2>&1

printf 'Completed actual shifted-KDE morph proof-of-concept: %s\n' "${out}"
