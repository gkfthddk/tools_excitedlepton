#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RUN_TAG=${1:-fixedtail_full_v1}
RUN_DIR=${SCRIPT_DIR}/runs/${RUN_TAG}
if [[ -e "${RUN_DIR}" ]]; then
  printf 'Run directory already exists: %s\n' "${RUN_DIR}" >&2
  exit 1
fi

mkdir -p "${RUN_DIR}/attempts" "${RUN_DIR}/logs"
: >"${RUN_DIR}/queue.tsv"
for label in 17Estar 17Mustar 18Estar 18Mustar; do
  seed_file=/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg${label}fitResult.txt
  while read -r mass _; do
    for candidate in final legacy; do
      printf '%s\t%s\t%s\n' "${label}" "${mass}" "${candidate}" \
        >>"${RUN_DIR}/queue.tsv"
    done
  done <"${seed_file}"
done

job_count=$(wc -l <"${RUN_DIR}/queue.tsv")
if (( job_count != 176 )); then
  printf 'Expected 176 jobs, found %d\n' "${job_count}" >&2
  exit 1
fi

cat >"${RUN_DIR}/fixedtail.sub" <<EOF
universe = vanilla
executable = ${SCRIPT_DIR}/run_fixedtail_job.sh
arguments = \$(label) \$(mass) \$(candidate) ${RUN_DIR}
output = ${RUN_DIR}/logs/\$(label)_m\$(mass)_\$(candidate).out
error = ${RUN_DIR}/logs/\$(label)_m\$(mass)_\$(candidate).err
log = ${RUN_DIR}/logs/condor.log
request_cpus = 1
request_memory = 2000MB
+JobBatchName = "sig_ft_ab"
queue label,mass,candidate from ${RUN_DIR}/queue.tsv
EOF

cat >"${RUN_DIR}/submit_workflow.sh" <<EOF
#!/usr/bin/env bash
set -euo pipefail
cd "${RUN_DIR}"
condor_submit fixedtail.sub
EOF
chmod +x "${RUN_DIR}/submit_workflow.sh"

cat >"${RUN_DIR}/summarize.sh" <<EOF
#!/usr/bin/env bash
set -euo pipefail
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
eval "\$(scramv1 runtime -sh)"
cd "${SCRIPT_DIR}"
python3 summarize_multistart.py "${RUN_DIR}" --expected-attempts 176 \
  | tee "${RUN_DIR}/summary.txt"
python3 summarize_fixedtail_regions.py "${RUN_DIR}" --expected-attempts 176 \
  | tee "${RUN_DIR}/region_summary.txt"
python3 summarize_full_fixedtail.py "${RUN_DIR}" \
  | tee "${RUN_DIR}/decision_summary.txt"
EOF
chmod +x "${RUN_DIR}/summarize.sh"

printf 'Prepared %s with %d jobs.\n' "${RUN_DIR}" "${job_count}"
printf 'Submit: cd %q && ./submit_workflow.sh\n' "${RUN_DIR}"
printf 'After completion: %q\n' "${RUN_DIR}/summarize.sh"
