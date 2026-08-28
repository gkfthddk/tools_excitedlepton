#!/usr/bin/env bash
set -euo pipefail

if (( $# != 1 )); then
  echo "Usage: $0 <scale-aware-run-tag>" >&2
  exit 2
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tools_dir="$(cd "${script_dir}/../.." && pwd)"
run_dir="${script_dir}/runs/$1"
workspace="${run_dir}/workspace_18Estar_m250_rookeyspdf_scaleaware.root"
tree="/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output/Official2018ULEstar_m250.root"

if [[ ! -f "${workspace}" ]]; then
  echo "Missing scale-aware workspace: ${workspace}" >&2
  exit 2
fi
if [[ ! -f "${tree}" ]]; then
  echo "Missing shifted signal tree: ${tree}" >&2
  exit 2
fi

eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scramv1 runtime -sh)"
cd "${tools_dir}"

export MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
mkdir -p "${MPLCONFIGDIR}"

output_prefix="${run_dir}/egm_shifted_mc_comparison"
set +e
python3 "${script_dir}/compare_shifted_mc_response.py" \
  --workspace "${workspace}" \
  --tree "${tree}" \
  --nuisance egm_scale_2018 \
  --rho 1.0 \
  --bins 30 \
  --comparison-min 350 \
  --comparison-max 4750 \
  --output-prefix "${output_prefix}" \
  >"${run_dir}/shifted_mc_comparison.log" 2>&1
status=$?
set -e

if [[ ! -f "${output_prefix}.json" ]]; then
  echo "Shifted-MC comparison failed before producing a report; inspect ${run_dir}/shifted_mc_comparison.log" >&2
elif (( status == 0 )); then
  echo "Shifted-MC response comparison passed."
else
  echo "Shifted-MC response comparison completed but did not pass the predeclared criteria." >&2
fi
echo "Report: ${run_dir}/egm_shifted_mc_comparison.json"
echo "Plot:   ${run_dir}/egm_shifted_mc_comparison.pdf"
exit "${status}"
