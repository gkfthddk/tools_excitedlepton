#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
tools_dir=$(cd -- "$script_dir/.." && pwd)
cmssw_src=$(cd -- "$tools_dir/.." && pwd)

cards_base=/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates
output_dir=/tmp/llgm_2016_reproduction
force=0

usage() {
  cat <<'EOF'
Usage: limit/run_2016_only_reproduction.sh [options]

Options:
  --cards-base DIR  Directory containing 2016e/ and 2016m/ cards
  --output-dir DIR  Output directory (default: /tmp/llgm_2016_reproduction)
  --force           Replace existing per-mass ROOT files and logs
  -h, --help        Show this help
EOF
}

while (($#)); do
  case "$1" in
    --cards-base) cards_base=$2; shift 2 ;;
    --output-dir) output_dir=$2; shift 2 ;;
    --force) force=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "$cmssw_src"
eval "$(scram runtime -sh)"
command -v combine >/dev/null

masses=(250 500 750 1000 1250 2000 2500 3000 3500 4000 4500 5000)
for channel in 2016e 2016m; do
  mkdir -p "$output_dir/$channel"
  for mass in "${masses[@]}"; do
    card="$cards_base/$channel/datacard_m${mass}.txt"
    result="$output_dir/$channel/higgsCombine.${channel}.AsymptoticLimits.mH${mass}.root"
    log="$output_dir/$channel/combine_${channel}_m${mass}.log"
    [[ -f "$card" ]] || { echo "Missing card: $card" >&2; exit 1; }
    if [[ -e "$result" || -e "$log" ]]; then
      ((force)) || { echo "Refusing to replace $result or $log; pass --force" >&2; exit 1; }
      rm -f -- "$result" "$log"
    fi
    (
      cd "$output_dir/$channel"
      combine -M AsymptoticLimits "$card" -m "$mass" -n ".$channel" >"$log" 2>&1
    )
  done
done

echo "Created 24 AsymptoticLimits ROOT files under $output_dir"
