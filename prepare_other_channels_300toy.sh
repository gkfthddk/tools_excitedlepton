#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

channels=("2017:e:17e:Estar:764322" "2017:m:17m:Mustar:764323" "2018:m:18m:Mustar:764324")
truths=("dijet:dj" "vv:vv" "atlas:at")

for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ toy_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    out_dir="ws_${tag}_${truth_short}_o_t300_s${toy_seed}"
    if [[ -e "${out_dir}" ]]; then
      echo "Refusing to overwrite existing setup: ${out_dir}" >&2
      exit 1
    fi
  done
done

for channel_spec in "${channels[@]}"; do
  IFS=: read -r year channel tag lepton toy_seed <<< "${channel_spec}"
  sigfit="sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg${year:2:2}${lepton}fitResult.txt"

  for truth_spec in "${truths[@]}"; do
    IFS=: read -r truth truth_short <<< "${truth_spec}"
    out_dir="ws_${tag}_${truth_short}_o_t300_s${toy_seed}"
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
      --sigfit "${sigfit}" \
      --num-toys 300 \
      --toy-seed "${toy_seed}" \
      --min-mass 250 \
      --max-mass 5000 \
      --include-extra-high-masses \
      --out-dir "${out_dir}"
  done
done

printf 'Prepared 9 full 300-toy setups. Submit each with:\n'
for channel_spec in "${channels[@]}"; do
  IFS=: read -r _ _ tag _ toy_seed <<< "${channel_spec}"
  for truth_spec in "${truths[@]}"; do
    IFS=: read -r _ truth_short <<< "${truth_spec}"
    printf '  (cd ws_%s_%s_o_t300_s%s && ./submit_workflow.sh)\n' "${tag}" "${truth_short}" "${toy_seed}"
  done
done
