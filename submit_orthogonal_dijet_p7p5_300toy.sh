#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if [[ "${1:-}" != "--submit" ]]; then
  echo "Usage: $0 --submit" >&2
  exit 2
fi

setups=(
  ws_18e_dj_o_p7p5_t300_seed750018
  ws_18e_vv_o_p7p5_t300_seed750018
  ws_18e_at_o_p7p5_t300_seed750018
)

for setup in "${setups[@]}"; do
  if [[ ! -x "${setup}/submit_workflow.sh" || ! -f "${setup}/workflow.dag" ]]; then
    echo "Incomplete or missing setup: ${setup}" >&2
    exit 1
  fi
done

for setup in "${setups[@]}"; do
  echo "Submitting ${setup}"
  (cd "${setup}" && ./submit_workflow.sh)
done
