#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="$(cd "${SCRIPT_DIR}/.." && pwd)"
NUM_TOYS="${NUM_TOYS:-300}"
BASE_SEED="${BASE_SEED:-790018}"
TOY_TAG="${TOY_TAG:-t300}"
TAG=p7p5_atlas2m0p2_${TOY_TAG}_seed${BASE_SEED}
REPORT_DIR="bias_report_18e_${TAG}"

export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib-$(id -u)}"
mkdir -p "${MPLCONFIGDIR}"
cd "${SCRIPT_DIR}"

if ! python3 -c 'import ROOT' >/dev/null 2>&1; then
  set +u
  source /cvmfs/cms.cern.ch/cmsset_default.sh
  cd "${CMSSW_SRC}"
  eval "$(scram runtime -sh)"
  set -u
  cd "${SCRIPT_DIR}"
fi

python3 summarize_bias_closure.py \
  --input "dijet:18edijet:ws_18e_dj_o_${TAG}" \
  --input "vv:18evv:ws_18e_vv_o_${TAG}" \
  --input "atlas:18eatlas:ws_18e_at_o_${TAG}" \
  --expected-files 198 \
  --expected-toys "${NUM_TOYS}" \
  --output-dir "${REPORT_DIR}"

python3 - "${REPORT_DIR}/fitdiag_inclusive_clean.csv" <<'PY'
import csv
import sys

with open(sys.argv[1], newline="") as handle:
    rows = [row for row in csv.DictReader(handle) if row["fit_type"] == "fixed"]
inclusive = max(abs(float(row["median_pull_inclusive"])) for row in rows)
clean = max(abs(float(row["median_pull_clean"])) for row in rows)
total = sum(int(row["nentries"]) for row in rows)
bad = sum(int(row["bad_status_count"]) for row in rows)
invalid = sum(int(row["invalid_error_count"]) for row in rows)
print(f"max_abs_inclusive_pull={inclusive:.6f}")
print(f"max_abs_clean_pull={clean:.6f}")
print(f"fixed_bad_status_fraction={bad / total:.8f}")
print(f"fixed_invalid_error_fraction={invalid / total:.8f}")
if inclusive >= 0.5 or clean >= 0.5:
    raise SystemExit("2018e Atlas-range candidate closure criterion failed")
PY
