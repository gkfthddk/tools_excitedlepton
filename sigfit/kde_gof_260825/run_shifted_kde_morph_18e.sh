#!/usr/bin/env bash
set -euo pipefail

if (( $# != 2 )); then
  printf 'Usage: %s <run-tag> <mass>\n' "$0" >&2
  exit 2
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tools_dir="$(cd "${script_dir}/../.." && pwd)"
tag=$1
mass=$2
if [[ ! "${mass}" =~ ^[0-9]+$ ]]; then
  printf 'Mass must be an integer: %s\n' "${mass}" >&2
  exit 2
fi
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

stem="18Estar_m${mass}"
python3 "${script_dir}/build_shifted_kde_morph.py" \
  --label 18Estar \
  --mass "${mass}" \
  --nuisance egm_scale_2018 \
  --source-workspace \
    "limit/AN260710_limit_20260710/shape_workspaces_v5/2018e/workspace18e${mass}.root" \
  --source-card \
    "limit/AN260710_limit_20260710/cards_v5/eeg/y2018eeg_${mass}.txt" \
  --signal-tree \
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output/Official2018ULEstar_m${mass}.root" \
  --output-dir "${out}" \
  --rho 1.0 \
  >"${out}/build.log" 2>&1

text2workspace.py "${out}/card_${stem}_kdemorph.txt" \
  -o "${out}/combined_${stem}_kdemorph.root" \
  >"${out}/text2workspace.log" 2>&1
text2workspace.py "${out}/card_${stem}_analytic_control.txt" \
  -o "${out}/combined_${stem}_analytic_control.root" \
  >"${out}/text2workspace_control.log" 2>&1

cd "${out}"
combine -M FitDiagnostics "combined_${stem}_kdemorph.root" \
  -n "_kdemorph_m${mass}" -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >"fitdiagnostics_kdemorph_m${mass}.log" 2>&1
combine -M FitDiagnostics "combined_${stem}_analytic_control.root" \
  -n "_control_m${mass}" -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >"fitdiagnostics_control_m${mass}.log" 2>&1

cd "${tools_dir}"
python3 "${script_dir}/summarize_kdemorph_ab.py" \
  --run-dir "${out}" \
  --label 18Estar \
  --mass "${mass}" \
  --nuisance egm_scale_2018 \
  --combine-bin eeg \
  >"${out}/combine_ab_summary.log" 2>&1

printf 'Completed 18e M%s shifted-KDE morph test: %s\n' "${mass}" "${out}"
