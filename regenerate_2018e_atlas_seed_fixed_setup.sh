#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

python3 make_bias_setup.py \
  --year 2018 \
  --channel e \
  --workspace-mode fixedmc \
  --fixedmc-truth-model atlas \
  --fixedmc-debug-multipdf \
  --dimensionless-dijet \
  --safe-background-functions \
  --num-toys 100 \
  --out-dir workspaces_2018e_fixedmc_atlas_seed_fixed
