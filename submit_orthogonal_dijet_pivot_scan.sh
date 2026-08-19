#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

if [[ "${1:-}" != "--submit" ]]; then
  echo "Usage: $0 --submit" >&2
  echo "This explicit flag submits all 12 prepared pivot-scan DAGs." >&2
  exit 2
fi

NUM_TOYS="${NUM_TOYS:-100}"
pivot_tags=(p7p0 p7p5 p8p0 p18p0)
truths=(dj vv at)

for pivot_tag in "${pivot_tags[@]}"; do
  for truth in "${truths[@]}"; do
    setup="ws_18e_${truth}_o_${pivot_tag}_t${NUM_TOYS}"
    if [[ ! -x "${setup}/submit_workflow.sh" || ! -f "${setup}/workflow.dag" ]]; then
      echo "Incomplete or missing setup: ${setup}" >&2
      exit 1
    fi
  done
done

for pivot_tag in "${pivot_tags[@]}"; do
  for truth in "${truths[@]}"; do
    setup="ws_18e_${truth}_o_${pivot_tag}_t${NUM_TOYS}"
    echo "Submitting ${setup}"
    (cd "${setup}" && ./submit_workflow.sh)
  done
done
