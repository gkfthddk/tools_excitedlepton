#!/usr/bin/env bash
set -euo pipefail

if (( $# != 1 )); then
  printf 'Usage: %s <scale-response-run-tag>\n' "$0" >&2
  exit 2
fi

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd "${script_dir}/../.." && pwd)
run_dir="${script_dir}/runs/$1"
candidate_workspace="${run_dir}/combined_18Estar_m250_rookeyspdf_scaleaware.root"
control_card="${run_dir}/card_18Estar_m250_analytic_control.txt"
control_workspace="${run_dir}/combined_18Estar_m250_analytic_control.root"
for path in "$candidate_workspace" "$control_card"; do
  if [[ ! -f "$path" ]]; then
    printf 'Missing response-stage input: %s\n' "$path" >&2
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
  -n _kde_scaleaware_m250 -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >fitdiagnostics_kde_scaleaware_m250.log 2>&1
combine -M FitDiagnostics "$(basename "$control_workspace")" \
  -n _control_m250 -t -1 --expectSignal 1 --rMin -5 --rMax 5 \
  --cminDefaultMinimizerStrategy 0 --saveWorkspace \
  >fitdiagnostics_control_m250.log 2>&1

printf 'Completed scale-aware KDE Combine A/B: %s\n' "$run_dir"
