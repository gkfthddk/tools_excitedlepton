#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

NUM_TOYS=1000
BASE_SEED=760018
PIVOT_GEV=7.5
PIVOT_TAG=p7p5
TOY_TAG=t1k
truths=("dijet:dj" "vv:vv" "atlas:at")
sigfit="sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt"

for truth_spec in "${truths[@]}"; do
  IFS=: read -r _ truth_short <<< "${truth_spec}"
  out_dir="ws_18e_${truth_short}_o_${PIVOT_TAG}_${TOY_TAG}_seed${BASE_SEED}"
  if [[ -e "${out_dir}" ]]; then
    echo "Refusing to overwrite existing setup: ${out_dir}" >&2
    exit 1
  fi
done

for truth_spec in "${truths[@]}"; do
  IFS=: read -r truth truth_short <<< "${truth_spec}"
  out_dir="ws_18e_${truth_short}_o_${PIVOT_TAG}_${TOY_TAG}_seed${BASE_SEED}"
  python3 make_bias_setup.py \
    --year 2018 \
    --channel e \
    --workspace-mode fixedmc \
    --fixedmc-truth-model "${truth}" \
    --fixedmc-use-validated-ortho-settings \
    --fixedmc-debug-models dijet,vv,atlas \
    --safe-background-functions \
    --dimensionless-dijet \
    --background-basis dimensionless_rawmapped_fixed_endpoint_orthodijet \
    --orthogonal-dijet-pivot-gev "${PIVOT_GEV}" \
    --fixedmc-m2000-dijet-strategy 0 \
    --sigfit "${sigfit}" \
    --num-toys "${NUM_TOYS}" \
    --toy-seed "${BASE_SEED}" \
    --toy-seed-mode per-job \
    --min-mass 250 \
    --max-mass 5000 \
    --include-extra-high-masses \
    --out-dir "${out_dir}"
done

python3 - <<'PY'
import math
import re
from pathlib import Path

setups = [
    Path("ws_18e_dj_o_p7p5_t1k_seed760018"),
    Path("ws_18e_vv_o_p7p5_t1k_seed760018"),
    Path("ws_18e_at_o_p7p5_t1k_seed760018"),
]
expected_pivot = 7.5 / 13000.0
pivot_pattern = re.compile(r"dijet_1\*log\(\(mllg/13000\.\)/(.*?)\)")
global_seeds = set()

for setup in setups:
    macros = sorted((setup / "scripts").glob("makeRooMultiPdfWorkspace_18Estar*.C"))
    cards = sorted((setup / "datacards").glob("bias-shapes-Mllg-*.txt"))
    toy_rows = [line.split() for line in (setup / "toy_jobs.txt").read_text().splitlines()]
    fit_rows = [line.split() for line in (setup / "fitdiag_jobs.txt").read_text().splitlines()]
    counts = (len(macros), len(cards), len(toy_rows), len(fit_rows))
    if counts != (22, 22, 66, 198):
        raise SystemExit(f"{setup}: unexpected macro/card/toy/fit counts {counts}")

    for macro in macros:
        match = pivot_pattern.search(macro.read_text())
        if not match or not math.isclose(
            float(match.group(1)), expected_pivot, rel_tol=2e-11
        ):
            raise SystemExit(f"{macro}: Dijet pivot is not 7.5 GeV")

    toy_seeds = {(row[0], row[1], row[3], row[4]): row[5] for row in toy_rows}
    if len(toy_seeds) != 66 or len(set(toy_seeds.values())) != 66:
        raise SystemExit(f"{setup}: toy seeds are not unique")
    for row in fit_rows:
        key = (row[0], row[1], row[2], row[3])
        if toy_seeds.get(key) != row[6]:
            raise SystemExit(f"{setup}: FitDiagnostics seed mismatch for {key}")
    overlap = global_seeds.intersection(toy_seeds.values())
    if overlap:
        raise SystemExit(f"{setup}: cross-truth seed collision: {sorted(overlap)}")
    global_seeds.update(toy_seeds.values())

if len(global_seeds) != 198:
    raise SystemExit(f"expected 198 globally unique toy seeds, found {len(global_seeds)}")
print("Validated three fresh 7.5 GeV 1000-toy setups and 198 globally unique per-job seeds")
PY

echo "Prepared 7.5 GeV 1000-toy validation with base seed ${BASE_SEED}."
