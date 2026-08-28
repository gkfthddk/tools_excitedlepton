#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

channels=(
  "2017:e:17e:Estar:760017"
  "2017:m:17m:Mustar:760027"
  "2018:m:18m:Mustar:760028"
)
truths=("dijet:dj" "vv:vv" "atlas:at")

for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ base_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    out_dir="ws_${tag}_${truth_short}_o_p7p5_t1k_seed${base_seed}"
    if [[ -e "${out_dir}" ]]; then
      echo "Refusing to overwrite existing setup: ${out_dir}" >&2
      exit 1
    fi
  done
done

for channel_spec in "${channels[@]}"; do
  IFS=: read -r year channel tag lepton base_seed <<< "${channel_spec}"
  sigfit="sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg${year:2:2}${lepton}fitResult.txt"

  for truth_spec in "${truths[@]}"; do
    IFS=: read -r truth truth_short <<< "${truth_spec}"
    out_dir="ws_${tag}_${truth_short}_o_p7p5_t1k_seed${base_seed}"
    python3 make_bias_setup.py \
      --year "${year}" \
      --channel "${channel}" \
      --workspace-mode fixedmc \
      --fixedmc-truth-model "${truth}" \
      --fixedmc-use-validated-ortho-settings \
      --fixedmc-debug-models dijet,vv,atlas \
      --safe-background-functions \
      --dimensionless-dijet \
      --background-basis dimensionless_rawmapped_fixed_endpoint_orthodijet \
      --orthogonal-dijet-pivot-gev 7.5 \
      --fixedmc-m2000-dijet-strategy 0 \
      --sigfit "${sigfit}" \
      --num-toys 1000 \
      --toy-seed "${base_seed}" \
      --toy-seed-mode per-job \
      --min-mass 250 \
      --max-mass 5000 \
      --include-extra-high-masses \
      --out-dir "${out_dir}"
  done
done

python3 - <<'PY'
import math
import re
from pathlib import Path

setups = []
for tag, seed in (("17e", 760017), ("17m", 760027), ("18e", 760018), ("18m", 760028)):
    for truth in ("dj", "vv", "at"):
        setups.append(Path(f"ws_{tag}_{truth}_o_p7p5_t1k_seed{seed}"))

expected_pivot = 7.5 / 13000.0
pivot_pattern = re.compile(r"dijet_1\*log\(\(mllg/13000\.\)/(.*?)\)")
all_seeds = set()

for setup in setups:
    if not setup.is_dir():
        raise SystemExit(f"missing setup: {setup}")
    macros = sorted((setup / "scripts").glob("makeRooMultiPdfWorkspace_*.C"))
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
    overlap = all_seeds.intersection(toy_seeds.values())
    if overlap:
        raise SystemExit(f"{setup}: global seed collision: {sorted(overlap)}")
    all_seeds.update(toy_seeds.values())

if len(all_seeds) != 792:
    raise SystemExit(f"expected 792 globally unique toy seeds, found {len(all_seeds)}")
print("Validated 12 final 7.5 GeV setups and 792 globally unique per-job seeds")
PY

echo "Prepared nine remaining 7.5 GeV 1000-toy validation setups."
