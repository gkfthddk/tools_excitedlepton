#!/usr/bin/env bash
set -euo pipefail

mode="${1:-subset}"
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "${mode}" in
  subset)
    max_files=1
    output_dir="${script_dir}/outputs/cr_subset_test"
    label="Subset workflow test: one file per component"
    ;;
  full)
    max_files=0
    output_dir="${script_dir}/outputs/cr_full"
    label=""
    ;;
  *)
    echo "usage: $0 [subset|full]" >&2
    exit 2
    ;;
esac

export MPLCONFIGDIR="/tmp/matplotlib-$(id -u)"
mkdir -p "${MPLCONFIGDIR}"
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scram runtime -sh)"
cd "${script_dir}"

python3 make_cr_comparison.py \
  --years 2017 2018 \
  --max-files-per-component "${max_files}" \
  --output-dir "${output_dir}" \
  --label "${label}"
