#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: prepare_v6_candidate_limits.sh [--workspaces-only|--cards-only] [--force-workspaces]

Build v6 candidate workspaces with the bias-validated 7.5 GeV Orthogonal-Dijet background basis,
then create cards with year-channel-decorrelated background parameters and
fixed VV/Atlas endpoint powers. This script prepares and validates inputs; it
does not approve v6 or submit expected-limit jobs.
EOF
}

MODE="all"
FORCE_WORKSPACES=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspaces-only) MODE="workspaces"; shift ;;
    --cards-only) MODE="cards"; shift ;;
    --force-workspaces) FORCE_WORKSPACES=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
CMSSW_SRC="$(cd "${TOOLS_DIR}/.." && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
SOURCE_WS="${PRODUCTION_DIR}/shape_workspaces_v5"
V6_WS="${PRODUCTION_DIR}/shape_workspaces_v6_candidate_atlas2m0p2"
V6_CARDS="${PRODUCTION_DIR}/cards_v6_candidate_atlas2m0p2"
V6_COMBINED="${PRODUCTION_DIR}/combined_v6_candidate_atlas2m0p2"
SHAPE_SYST="${PRODUCTION_DIR}/signal_shape_systematics_AN260710_v4.tsv"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${CMSSW_SRC}"
eval "$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"

if [[ "${MODE}" != "cards" ]]; then
  rebuild_args=(
    --input-base "${SOURCE_WS}"
    --output-base "${V6_WS}"
    --pivot-gev 7.5
    --atlas2-min-2018e -0.2
    --strategy 0
    --report "${V6_WS}/background_fit_domain_audit.tsv"
  )
  if (( FORCE_WORKSPACES == 1 )); then
    rebuild_args+=(--force)
  fi
  python3 rebuild_dimensionless_background_workspaces.py "${rebuild_args[@]}"
  python3 validate_v6_background_model.py \
    --workspace-base "${V6_WS}" \
    --source-base "${SOURCE_WS}" \
    --skip-cards
fi

if [[ "${MODE}" != "workspaces" ]]; then
  for channel in eeg mmg; do
    if [[ "${channel}" == "eeg" ]]; then
      tag2017="2017e"
      tag2018="2018e"
    else
      tag2017="2017m"
      tag2018="2018m"
    fi
    "${SCRIPT_DIR}/make_datacards_eeg_1718.sh" \
      --channel "${channel}" \
      --out-dir "${V6_CARDS}/${channel}" \
      --ws-2017 "${V6_WS}/${tag2017}" \
      --ws-2018 "${V6_WS}/${tag2018}" \
      --signal-shape-syst "${SHAPE_SYST}"
    "${SCRIPT_DIR}/make_combine_cards_1718.sh" \
      --channel "${channel}" \
      --input-dir "${V6_CARDS}/${channel}" \
      --output-dir "${V6_COMBINED}/${channel}" \
      --decorrelated-background \
      --fixed-background-endpoints
  done
  python3 validate_v6_background_model.py \
    --workspace-base "${V6_WS}" \
    --source-base "${SOURCE_WS}" \
    --cards-base "${V6_CARDS}" \
    --combined-base "${V6_COMBINED}"
fi

echo "v6 candidate preparation complete. This does not approve v6."
echo "No Combine jobs were submitted. If an explicit validation plan approves a candidate limit scan, dry-run with:"
echo "  ${SCRIPT_DIR}/submit_combine_limits_condor.sh --input-base ${V6_COMBINED} --output-base ${PRODUCTION_DIR}/outputs_v6_candidate --batch-name llgm_limits_v6_candidate --dry-run"
