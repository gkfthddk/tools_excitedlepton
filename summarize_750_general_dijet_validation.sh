#!/usr/bin/env bash
set -euo pipefail

MODE="${MODE:-screen}"
case "${MODE}" in
  screen) NUM_TOYS=300; TOY_TAG=t300; SEED_PREFIX=77 ;;
  final) NUM_TOYS=1000; TOY_TAG=t1k; SEED_PREFIX=78 ;;
  *) echo "MODE must be screen or final" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CMSSW_SRC="${CMSSW_SRC:-$(cd "${SCRIPT_DIR}/.." && pwd)}"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/matplotlib-$(id -u)}"
mkdir -p "${MPLCONFIGDIR}"
cd "${SCRIPT_DIR}"

if ! python3 -c 'import ROOT' >/dev/null 2>&1; then
  echo "PyROOT is unavailable; loading the CMSSW runtime from ${CMSSW_SRC}"
  set +u
  source /cvmfs/cms.cern.ch/cmsset_default.sh
  cd "${CMSSW_SRC}"
  eval "$(scram runtime -sh)"
  set -u
  cd "${SCRIPT_DIR}"
fi

if ! python3 -c 'import ROOT' >/dev/null 2>&1; then
  echo "Unable to import ROOT after loading the CMSSW runtime" >&2
  exit 1
fi

channels=(
  "17e:${SEED_PREFIX}0017"
  "17m:${SEED_PREFIX}0027"
  "18e:${SEED_PREFIX}0018"
  "18m:${SEED_PREFIX}0028"
)

for channel_spec in "${channels[@]}"; do
  IFS=: read -r tag base_seed <<< "${channel_spec}"
  python3 summarize_bias_closure.py \
    --input "dijet:${tag}dijet:ws_${tag}_dj_o_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}" \
    --input "vv:${tag}vv:ws_${tag}_vv_o_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}" \
    --input "atlas:${tag}atlas:ws_${tag}_at_o_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}" \
    --expected-files 9 \
    --expected-toys "${NUM_TOYS}" \
    --output-dir "bias_report_${tag}_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}"
done

python3 - "${TOY_TAG}" "${SEED_PREFIX}" <<'PY'
import csv
import sys
from pathlib import Path

toy_tag, seed_prefix = sys.argv[1:]
channels = (
    ("17e", f"{seed_prefix}0017"),
    ("17m", f"{seed_prefix}0027"),
    ("18e", f"{seed_prefix}0018"),
    ("18m", f"{seed_prefix}0028"),
)
output = Path(f"m750_dijetgeneral_{toy_tag}_summary.csv")
fields = [
    "year_channel", "max_abs_inclusive_pull", "max_abs_clean_pull",
    "fixed_bad_status_fraction", "fixed_invalid_error_fraction", "passes",
]
rows_out = []
for tag, seed in channels:
    report = Path(
        f"bias_report_{tag}_p7p5_m750_dijetgeneral_{toy_tag}_seed{seed}"
    ) / "fitdiag_inclusive_clean.csv"
    with report.open(newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["fit_type"] == "fixed"]
    inclusive = max(abs(float(row["median_pull_inclusive"])) for row in rows)
    clean = max(abs(float(row["median_pull_clean"])) for row in rows)
    total = sum(int(row["nentries"]) for row in rows)
    bad = sum(int(row["bad_status_count"]) for row in rows)
    invalid = sum(int(row["invalid_error_count"]) for row in rows)
    rows_out.append({
        "year_channel": tag,
        "max_abs_inclusive_pull": inclusive,
        "max_abs_clean_pull": clean,
        "fixed_bad_status_fraction": bad / total,
        "fixed_invalid_error_fraction": invalid / total,
        "passes": inclusive < 0.5 and clean < 0.5,
    })

with output.open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows_out)
print(f"Wrote {output}")
if not all(row["passes"] for row in rows_out):
    raise SystemExit("M750 general-Dijet closure criterion failed")
PY
