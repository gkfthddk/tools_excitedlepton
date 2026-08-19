#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: prepare_background_correlation_ab.sh [options]

Prepare the focused 250/500 GeV four-way background-correlation A/B test.

Options:
  --base-dir DIR  Output base (default: AN260710_limit_20260710/bkgcorr_ab)
  --submit        Submit the 16 prepared HTCondor jobs
  -h, --help      Show this help

Cases:
  sh-sh  shared continuous parameters, shared pdf_index (v4)
  sh-di  shared continuous parameters, decorrelated pdf_index
  di-sh  decorrelated continuous parameters, shared pdf_index
  di-di  decorrelated continuous parameters, decorrelated pdf_index (v5)
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
BASE_DIR="${PRODUCTION_DIR}/bkgcorr_ab"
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

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

V4_WS="${PRODUCTION_DIR}/shape_workspaces_v4"
V5_WS="${PRODUCTION_DIR}/shape_workspaces_v5"
SHAPE_SYST="${PRODUCTION_DIR}/signal_shape_systematics_AN260710_v4.tsv"

for channel in eeg mmg; do
  if [[ "${channel}" == "eeg" ]]; then
    tag="e"
  else
    tag="m"
  fi
  for mode in index continuous; do
    if [[ "${mode}" == "index" ]]; then
      case_name="sh-di"
    else
      case_name="di-sh"
    fi
    python3 "${SCRIPT_DIR}/decorrelate_background_workspaces.py" \
      --channel "${channel}" \
      --mode "${mode}" \
      --masses 250,500 \
      --input-2017 "${V4_WS}/2017${tag}" \
      --input-2018 "${V4_WS}/2018${tag}" \
      --output-2017 "${BASE_DIR}/ws/${case_name}/2017${tag}" \
      --output-2018 "${BASE_DIR}/ws/${case_name}/2018${tag}"
  done
done

for case_name in sh-sh sh-di di-sh di-di; do
  case "${case_name}" in
    sh-sh)
      mode="shared"
      workspace_base="${V4_WS}"
      ;;
    sh-di)
      mode="index"
      workspace_base="${BASE_DIR}/ws/sh-di"
      ;;
    di-sh)
      mode="continuous"
      workspace_base="${BASE_DIR}/ws/di-sh"
      ;;
    di-di)
      mode="all"
      workspace_base="${V5_WS}"
      ;;
  esac

  for channel in eeg mmg; do
    if [[ "${channel}" == "eeg" ]]; then
      tag="e"
    else
      tag="m"
    fi
    cards="${BASE_DIR}/cards/${case_name}/${channel}"
    combined="${BASE_DIR}/combined/${case_name}/${channel}"
    "${SCRIPT_DIR}/make_datacards_eeg_1718.sh" \
      --channel "${channel}" \
      --out-dir "${cards}" \
      --ws-2017 "${workspace_base}/2017${tag}" \
      --ws-2018 "${workspace_base}/2018${tag}" \
      --signal-shape-syst "${SHAPE_SYST}" \
      --min-mass 250 --max-mass 500 --step 250
    "${SCRIPT_DIR}/make_combine_cards_1718.sh" \
      --channel "${channel}" \
      --input-dir "${cards}" \
      --output-dir "${combined}" \
      --background-correlation "${mode}"
  done

  submit_args=(
    --input-base "${BASE_DIR}/combined/${case_name}"
    --output-base "${BASE_DIR}/outputs/${case_name}"
    --batch-name "bkgab_${case_name}"
    --skip-existing
  )
  if (( SUBMIT == 0 )); then
    submit_args+=(--dry-run)
  fi
  "${SCRIPT_DIR}/submit_combine_limits_condor.sh" "${submit_args[@]}"
done

echo
echo "Prepared four cases under ${BASE_DIR}"
if (( SUBMIT == 0 )); then
  echo "No jobs submitted. Review the cards, then run:"
  echo "  ${SCRIPT_DIR}/prepare_background_correlation_ab.sh --base-dir ${BASE_DIR} --submit"
else
  echo "Submitted 16 jobs (4 cases x 2 channels x 2 masses)."
fi
