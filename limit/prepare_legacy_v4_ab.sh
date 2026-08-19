#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: prepare_legacy_v4_ab.sh [options]

Prepare the controlled 250/500 GeV legacy-to-v4 expected-limit decomposition.

Options:
  --base-dir DIR  Output base (default: AN260710_limit_20260710/legacy_v4_ab)
  --submit        Submit the 16 prepared HTCondor jobs
  -h, --help      Show this help

Cases:
  ll  legacy signal + legacy nuisances
  fl  final signal + legacy nuisances
  fs  final signal + v4 scale/resolution nuisances
  fv  final signal + full v4 nuisances
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
BASE_DIR="${PRODUCTION_DIR}/legacy_v4_ab"
SUBMIT=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --base-dir)
      BASE_DIR="$2"
      shift 2
      ;;
    --submit)
      SUBMIT=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 2
      ;;
  esac
done

python3 "${SCRIPT_DIR}/prepare_legacy_v4_ab.py" \
  --output-base "${BASE_DIR}/cards"

for case_name in ll fl fs fv; do
  submit_args=(
    --input-base "${BASE_DIR}/cards/${case_name}"
    --output-base "${BASE_DIR}/outputs/${case_name}"
    --batch-name "lv4ab_${case_name}"
    --skip-existing
  )
  if (( SUBMIT == 0 )); then
    submit_args+=(--dry-run)
  fi
  "${SCRIPT_DIR}/submit_combine_limits_condor.sh" "${submit_args[@]}"
done

echo
echo "Prepared legacy-to-v4 A/B under ${BASE_DIR}"
if (( SUBMIT == 0 )); then
  echo "No jobs submitted. Review card_manifest.tsv, then run:"
  echo "  ${SCRIPT_DIR}/prepare_legacy_v4_ab.sh --base-dir ${BASE_DIR} --submit"
else
  echo "Submitted 16 jobs (4 cases x 2 channels x 2 masses)."
fi
