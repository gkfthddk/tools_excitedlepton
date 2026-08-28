#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

NUM_TOYS="${NUM_TOYS:-300}"
BASE_SEED="${BASE_SEED:-790018}"
TOY_TAG="${TOY_TAG:-t300}"
ATLAS2_MIN=-0.2
TAG=p7p5_atlas2m0p2_${TOY_TAG}_seed${BASE_SEED}
SIGFIT="sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt"
truths=("dijet:dj" "vv:vv" "atlas:at")

for truth_spec in "${truths[@]}"; do
  IFS=: read -r _ truth_short <<< "${truth_spec}"
  out_dir="ws_18e_${truth_short}_o_${TAG}"
  if [[ -e "${out_dir}" ]]; then
    echo "Refusing to overwrite existing setup: ${out_dir}" >&2
    exit 1
  fi
done

for truth_spec in "${truths[@]}"; do
  IFS=: read -r truth truth_short <<< "${truth_spec}"
  out_dir="ws_18e_${truth_short}_o_${TAG}"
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
    --orthogonal-dijet-pivot-gev 7.5 \
    --rawmapped-atlas2-min "${ATLAS2_MIN}" \
    --fixedmc-m2000-dijet-strategy 0 \
    --sigfit "${SIGFIT}" \
    --num-toys "${NUM_TOYS}" \
    --toy-seed "${BASE_SEED}" \
    --toy-seed-mode per-job \
    --min-mass 250 \
    --max-mass 5000 \
    --include-extra-high-masses \
    --out-dir "${out_dir}"
done

python3 - "${TAG}" <<'PY'
import re
import sys
from pathlib import Path

tag = sys.argv[1]
setups = [Path(f"ws_18e_{truth}_o_{tag}") for truth in ("dj", "vv", "at")]
all_seeds = set()
atlas_pattern = re.compile(
    r'RooRealVar atlas_2\("atlas_2","atlas_2",1\.000000,-0\.200,(?:1\.800|2\.200)\);'
)
dijet_750_pattern = re.compile(
    r'RooRealVar dijet_1\("dijet_1","dijet_1",-1\.128000,-1\.9,-0\.3\);'
)

for setup in setups:
    macros = sorted((setup / "scripts").glob("makeRooMultiPdfWorkspace_18Estar*.C"))
    cards = sorted((setup / "datacards").glob("bias-shapes-Mllg-*.txt"))
    toy_rows = [line.split() for line in (setup / "toy_jobs.txt").read_text().splitlines()]
    fit_rows = [line.split() for line in (setup / "fitdiag_jobs.txt").read_text().splitlines()]
    if (len(macros), len(cards), len(toy_rows), len(fit_rows)) != (22, 22, 66, 198):
        raise SystemExit(f"{setup}: unexpected macro/card/toy/fit counts")
    for macro in macros:
        if not atlas_pattern.search(macro.read_text()):
            raise SystemExit(f"{macro}: Atlas lower bound is not -0.2")
    macro_750 = next(path for path in macros if path.stem.endswith("750"))
    if not dijet_750_pattern.search(macro_750.read_text()):
        raise SystemExit(f"{macro_750}: M750 Dijet bounds are not general")

    toy_seeds = {(row[0], row[1], row[3], row[4]): row[5] for row in toy_rows}
    if len(toy_seeds) != 66 or len(set(toy_seeds.values())) != 66:
        raise SystemExit(f"{setup}: toy seeds are not unique")
    for row in fit_rows:
        key = (row[0], row[1], row[2], row[3])
        if toy_seeds.get(key) != row[6]:
            raise SystemExit(f"{setup}: FitDiagnostics seed mismatch for {key}")
    overlap = all_seeds.intersection(toy_seeds.values())
    if overlap:
        raise SystemExit(f"{setup}: cross-truth seed collision: {sorted(overlap)}")
    all_seeds.update(toy_seeds.values())

if len(all_seeds) != 198:
    raise SystemExit(f"expected 198 globally unique toy seeds, found {len(all_seeds)}")

reference_seeds = set()
for pattern in (
    "ws_18e_*_o_p7p5_t1k_seed760018/toy_jobs.txt",
    "ws_18e_*_o_p7p5_m750_dijetgeneral_t1k_seed780018/toy_jobs.txt",
    "ws_18e_*_o_p7p5_atlas2m0p2_t300_seed790018/toy_jobs.txt",
):
    for path in Path(".").glob(pattern):
        if path.parent in setups:
            continue
        reference_seeds.update(
            line.split()[5] for line in path.read_text().splitlines() if line.strip()
        )
overlap = all_seeds.intersection(reference_seeds)
if overlap:
    raise SystemExit(f"seed collision with an existing final validation: {sorted(overlap)}")
print("Validated three fresh 2018e Atlas-range setups and 198 unique toy seeds")
PY

echo "Prepared candidate setups. Submit with:"
for truth_spec in "${truths[@]}"; do
  IFS=: read -r _ truth_short <<< "${truth_spec}"
  printf '  (cd ws_18e_%s_o_%s && ./submit_workflow.sh)\n' "${truth_short}" "${TAG}"
done
