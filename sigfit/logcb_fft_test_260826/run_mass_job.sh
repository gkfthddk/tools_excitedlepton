#!/usr/bin/env bash
set -euo pipefail

if (( $# != 1 )) || [[ ! "$1" =~ ^(250|500|750)$ ]]; then
  printf 'Usage: %s <250|500|750>\n' "$0" >&2
  exit 2
fi

mass=$1
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tools_dir="$(cd "${script_dir}/../.." && pwd)"
run_dir="${script_dir}/runs/m${mass}"
mkdir -p "${run_dir}"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "${tools_dir}"

python3 "${script_dir}/build_logcb_fft_candidate.py" \
  --mass "${mass}" \
  --source-workspace \
    "limit/AN260710_limit_20260710/shape_workspaces_v5/2018e/workspace18e${mass}.root" \
  --source-card \
    "limit/AN260710_limit_20260710/cards_v5/eeg/y2018eeg_${mass}.txt" \
  --output-dir "${run_dir}" \
  >"${run_dir}/build.log" 2>&1

text2workspace.py "${run_dir}/card_18Estar_m${mass}_logcbfft.txt" \
  -o "${run_dir}/combined_18Estar_m${mass}_logcbfft.root" \
  >"${run_dir}/text2workspace.log" 2>&1

python3 "${script_dir}/audit_combine_workspace.py" \
  "${run_dir}/combined_18Estar_m${mass}_logcbfft.root" \
  --output "${run_dir}/combine_workspace_audit.json" \
  >"${run_dir}/combine_workspace_audit.log" 2>&1

cd "${run_dir}"
start_seconds=$SECONDS
combine -M MultiDimFit "combined_18Estar_m${mass}_logcbfft.root" \
  -n "_logcbfft_m${mass}" \
  -t -1 --expectSignal 1 \
  --algo singles --robustFit 1 \
  --rMin 0 --rMax 3 --saveNLL \
  --cminDefaultMinimizerStrategy 0 \
  >"multidimfit.log" 2>&1
elapsed_seconds=$((SECONDS - start_seconds))

python3 "${script_dir}/summarize_fit.py" \
  "higgsCombine_logcbfft_m${mass}.MultiDimFit.mH120.root" \
  --mass "${mass}" \
  --elapsed-seconds "${elapsed_seconds}" \
  --output "fit_summary.json" \
  >"fit_summary.log" 2>&1

printf 'M%s log-CB RooFFTConvPdf test complete in %ss\n' "${mass}" "${elapsed_seconds}"
