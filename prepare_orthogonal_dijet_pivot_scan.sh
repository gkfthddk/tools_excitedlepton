#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

NUM_TOYS="${NUM_TOYS:-100}"
BASE_SEED="${BASE_SEED:-730018}"
pivots=("7.0:p7p0" "7.5:p7p5" "8.0:p8p0" "18.0:p18p0")
truths=("dijet:dj" "vv:vv" "atlas:at")
sigfit="sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt"

for pivot_spec in "${pivots[@]}"; do
  IFS=: read -r _ pivot_tag <<< "${pivot_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    out_dir="ws_18e_${truth_short}_o_${pivot_tag}_t${NUM_TOYS}"
    if [[ -e "${out_dir}" ]]; then
      echo "Refusing to overwrite existing setup: ${out_dir}" >&2
      exit 1
    fi
  done
done

for pivot_spec in "${pivots[@]}"; do
  IFS=: read -r pivot pivot_tag <<< "${pivot_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r truth truth_short <<< "${truth_spec}"
    out_dir="ws_18e_${truth_short}_o_${pivot_tag}_t${NUM_TOYS}"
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
      --orthogonal-dijet-pivot-gev "${pivot}" \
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
done

python3 - "${NUM_TOYS}" <<'PY'
import math
import re
import sys
from pathlib import Path

num_toys = sys.argv[1]
pivots = ((7.0, "p7p0"), (7.5, "p7p5"), (8.0, "p8p0"), (18.0, "p18p0"))
truths = ("dj", "vv", "at")
seed_maps = {}

for pivot, pivot_tag in pivots:
    for truth in truths:
        setup = Path(f"ws_18e_{truth}_o_{pivot_tag}_t{num_toys}")
        macros = sorted((setup / "scripts").glob("makeRooMultiPdfWorkspace_18Estar*.C"))
        cards = sorted((setup / "datacards").glob("bias-shapes-Mllg-*.txt"))
        toy_rows = [line.split() for line in (setup / "toy_jobs.txt").read_text().splitlines()]
        fit_rows = [line.split() for line in (setup / "fitdiag_jobs.txt").read_text().splitlines()]
        if (len(macros), len(cards), len(toy_rows), len(fit_rows)) != (22, 22, 66, 198):
            raise SystemExit(
                f"{setup}: expected 22 macros/cards, 66 toy jobs, and 198 fit jobs; "
                f"found {len(macros)}, {len(cards)}, {len(toy_rows)}, {len(fit_rows)}"
            )

        expected = pivot / 13000.0
        pattern = re.compile(r"dijet_1\*log\(\(mllg/13000\.\)/(.*?)\)")
        for macro in macros:
            match = pattern.search(macro.read_text())
            if not match or not math.isclose(float(match.group(1)), expected, rel_tol=2e-11):
                raise SystemExit(f"{macro}: Dijet pivot does not match {pivot} GeV")

        toy_seeds = {(row[0], row[1], row[3], row[4]): row[5] for row in toy_rows}
        if len(toy_seeds) != 66 or len(set(toy_seeds.values())) != 66:
            raise SystemExit(f"{setup}: toy-job seeds are not unique")
        for row in fit_rows:
            key = (row[0], row[1], row[2], row[3])
            if toy_seeds.get(key) != row[6]:
                raise SystemExit(f"{setup}: FitDiagnostics seed mismatch for {key}")

        previous = seed_maps.setdefault(truth, toy_seeds)
        if previous != toy_seeds:
            raise SystemExit(f"{setup}: paired A/B toy seeds differ across pivots")

print("Validated 12 fresh setups: pivot macros, job counts, and paired per-job seeds match")
PY

printf 'Prepared 2018e pivot scan with %s toys per job. Submit each DAG with:\n' "${NUM_TOYS}"
for pivot_spec in "${pivots[@]}"; do
  IFS=: read -r _ pivot_tag <<< "${pivot_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    printf '  (cd ws_18e_%s_o_%s_t%s && ./submit_workflow.sh)\n' "${truth_short}" "${pivot_tag}" "${NUM_TOYS}"
  done
done
