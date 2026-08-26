#!/usr/bin/env bash
set -euo pipefail

year="${1:-2017}"
max_events="${2:-10000}"

legacy_base=/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "${year}" in
  2017)
    input_root="${legacy_base}/Analysis_SkimTree/output/2017DY_Estar_00.root"
    sf_map="${legacy_base}/SF_official/UL2017_priNtuple_tagpt35TightID/tnpEleTrig/passingHLT2/egammaEffi.txt_EGM2D.root"
    ;;
  2018)
    input_root="${legacy_base}/Analysis_SkimTree/output/2018DY_Estar_00.root"
    sf_map="${legacy_base}/SF_official/UL2018_priNtuple_tagpt35TightID/tnpEleTrig/passingHLT2/egammaEffi.txt_EGM2D.root"
    ;;
  *)
    echo "usage: $0 [2017|2018] [max-events]" >&2
    exit 2
    ;;
esac

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "$(scram runtime -sh)"
cd "${script_dir}"

python3 audit_legacy_skim_weights.py \
  --year "${year}" \
  --input "${input_root}" \
  --sf-map "${sf_map}" \
  --max-events "${max_events}" \
  --output "outputs/smoke_${year}_DY_Estar_00.json"
