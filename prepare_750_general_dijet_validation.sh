#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: MODE=screen|final ./prepare_750_general_dijet_validation.sh

Prepare fresh M750-only bias-closure setups for the general Dijet bounds.
screen: 300 toys with 7700xx seeds (default)
final:  1000 toys with 7800xx seeds

This script prepares setups and prints submission commands. It does not submit.
EOF
}

MODE="${MODE:-screen}"
if [[ $# -gt 0 ]]; then
  case "$1" in
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2 ;;
  esac
fi
case "${MODE}" in
  screen)
    NUM_TOYS=300
    TOY_TAG=t300
    SEED_PREFIX=77
    ;;
  final)
    NUM_TOYS=1000
    TOY_TAG=t1k
    SEED_PREFIX=78
    ;;
  *)
    echo "MODE must be screen or final" >&2
    usage
    exit 2
    ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

channels=(
  "2017:e:17e:Estar:${SEED_PREFIX}0017"
  "2017:m:17m:Mustar:${SEED_PREFIX}0027"
  "2018:e:18e:Estar:${SEED_PREFIX}0018"
  "2018:m:18m:Mustar:${SEED_PREFIX}0028"
)
truths=("dijet:dj" "vv:vv" "atlas:at")

for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ base_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    out_dir="ws_${tag}_${truth_short}_o_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}"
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
    out_dir="ws_${tag}_${truth_short}_o_p7p5_m750_dijetgeneral_${TOY_TAG}_seed${base_seed}"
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
      --fixedmc-m2000-dijet-strategy 0 \
      --orthogonal-dijet-pivot-gev 7.5 \
      --sigfit "${sigfit}" \
      --num-toys "${NUM_TOYS}" \
      --toy-seed "${base_seed}" \
      --toy-seed-mode per-job \
      --min-mass 750 \
      --max-mass 750 \
      --no-extra-high-masses \
      --out-dir "${out_dir}"
  done
done

python3 - "${TOY_TAG}" "${NUM_TOYS}" "${SEED_PREFIX}" <<'PY'
import re
import sys
from pathlib import Path

toy_tag, num_toys, seed_prefix = sys.argv[1:]
channels = (
    ("17e", f"{seed_prefix}0017"),
    ("17m", f"{seed_prefix}0027"),
    ("18e", f"{seed_prefix}0018"),
    ("18m", f"{seed_prefix}0028"),
)
setups = [
    Path(f"ws_{tag}_{truth}_o_p7p5_m750_dijetgeneral_{toy_tag}_seed{seed}")
    for tag, seed in channels
    for truth in ("dj", "vv", "at")
]
all_seeds = set()
pattern = re.compile(
    r'RooRealVar dijet_1\("dijet_1","dijet_1",-1\.128000,-1\.9,-0\.3\);'
)
for setup in setups:
    macros = list((setup / "scripts").glob("makeRooMultiPdfWorkspace_*750.C"))
    cards = list((setup / "datacards").glob("bias-shapes-Mllg-750.txt"))
    toy_rows = [line.split() for line in (setup / "toy_jobs.txt").read_text().splitlines()]
    fit_rows = [line.split() for line in (setup / "fitdiag_jobs.txt").read_text().splitlines()]
    if (len(macros), len(cards), len(toy_rows), len(fit_rows)) != (1, 1, 3, 9):
        raise SystemExit(f"{setup}: unexpected macro/card/toy/fit counts")
    if not pattern.search(macros[0].read_text()):
        raise SystemExit(f"{macros[0]}: M750 does not use general Dijet bounds")
    toy_seeds = {(row[0], row[1], row[3], row[4]): row[5] for row in toy_rows}
    if len(toy_seeds) != 3 or len(set(toy_seeds.values())) != 3:
        raise SystemExit(f"{setup}: toy seeds are not unique")
    for row in fit_rows:
        key = (row[0], row[1], row[2], row[3])
        if toy_seeds.get(key) != row[6]:
            raise SystemExit(f"{setup}: FitDiagnostics seed mismatch for {key}")
    overlap = all_seeds.intersection(toy_seeds.values())
    if overlap:
        raise SystemExit(f"{setup}: global seed collision: {sorted(overlap)}")
    all_seeds.update(toy_seeds.values())

if len(all_seeds) != 36:
    raise SystemExit(f"expected 36 globally unique toy seeds, found {len(all_seeds)}")
print(
    f"Validated 12 M750 setups: {num_toys} toys/job, "
    "36 unique toy jobs, 108 matching FitDiagnostics jobs"
)
PY

echo "Prepared ${MODE} setups. Submit each DAG with:"
for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ base_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    printf '  (cd ws_%s_%s_o_p7p5_m750_dijetgeneral_%s_seed%s && ./submit_workflow.sh)\n' \
      "${tag}" "${truth_short}" "${TOY_TAG}" "${base_seed}"
  done
done
