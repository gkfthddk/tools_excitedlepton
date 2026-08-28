#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NUM_TOYS=1000 BASE_SEED=800018 TOY_TAG=t1k \
  exec "${SCRIPT_DIR}/summarize_2018e_atlas2_candidate_300toy.sh" "$@"
