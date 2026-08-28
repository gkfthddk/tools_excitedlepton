#!/usr/bin/env bash
set -euo pipefail

if (( $# < 1 || $# > 2 )); then
  printf 'Usage: %s <stage1-run-tag> [mass]\n' "$0" >&2
  exit 2
fi

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd "${script_dir}/../.." && pwd)
run_dir="${script_dir}/runs/$1"
mass=${2:-250}
if [[ ! "$mass" =~ ^[0-9]+$ ]]; then
  printf 'Mass must be an integer: %s\n' "$mass" >&2
  exit 2
fi
candidate_card="${run_dir}/card_18Estar_m${mass}_rookeyspdf.txt"
control_card="${run_dir}/card_18Estar_m${mass}_analytic_control.txt"
candidate_workspace="${run_dir}/combined_18Estar_m${mass}_rookeyspdf.root"
control_workspace="${run_dir}/combined_18Estar_m${mass}_analytic_control.root"
for path in "$candidate_card" "$control_card" "$candidate_workspace"; do
  if [[ ! -f "$path" ]]; then
    printf 'Missing stage-1 input: %s\n' "$path" >&2
    exit 1
  fi
done

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "$tools_dir"

text2workspace.py "$control_card" -o "$control_workspace" \
  >"${run_dir}/text2workspace_control.log" 2>&1

cd "$run_dir"
combine -M FitDiagnostics "$(basename "$candidate_workspace")" \
  -n "_kde_m${mass}" -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >"fitdiagnostics_kde_m${mass}.log" 2>&1
combine -M FitDiagnostics "$(basename "$control_workspace")" \
  -n "_control_m${mass}" -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >"fitdiagnostics_control_m${mass}.log" 2>&1

printf 'Completed KDE stage 2: %s\n' "$run_dir"
