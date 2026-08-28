#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

channels=(
  "2017:e:17e:Estar:760017"
  "2017:m:17m:Mustar:760027"
  "2018:e:18e:Estar:760018"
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
      --fixedmc-m2000-dijet-strategy 0 \
      --orthogonal-dijet-pivot-gev 7.5 \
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
from pathlib import Path

setups = sorted(Path(".").glob("ws_??[em]_*_o_p7p5_t1k_seed*"))
if len(setups) != 12:
    raise SystemExit(f"Expected 12 setups, found {len(setups)}")

all_seeds = set()
for setup in setups:
    toy_rows = [line.split() for line in (setup / "toy_jobs.txt").read_text().splitlines()]
    fit_rows = [line.split() for line in (setup / "fitdiag_jobs.txt").read_text().splitlines()]
    if len(toy_rows) != 66 or len(fit_rows) != 198:
        raise SystemExit(
            f"{setup}: expected 66 toy and 198 fit jobs, found {len(toy_rows)} and {len(fit_rows)}"
        )
    toy_seeds = {(row[0], row[1], row[3], row[4]): row[5] for row in toy_rows}
    if len(set(toy_seeds.values())) != 66:
        raise SystemExit(f"{setup}: toy seeds are not unique")
    for row in fit_rows:
        key = (row[0], row[1], row[2], row[3])
        if toy_seeds.get(key) != row[6]:
            raise SystemExit(f"{setup}: fit job seed does not match toy seed for {key}")
    all_seeds.update(toy_seeds.values())

if len(all_seeds) != 792:
    raise SystemExit(f"Expected 792 globally unique toy-job seeds, found {len(all_seeds)}")
print("Validated 12 setups: 792 unique toy jobs and 2376 matching FitDiagnostics jobs")
PY

printf 'Prepared 12 full 1000-toy setups. Submit each with:\n'
for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ base_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    printf '  (cd ws_%s_%s_o_p7p5_t1k_seed%s && ./submit_workflow.sh)\n' "${tag}" "${truth_short}" "${base_seed}"
  done
done
