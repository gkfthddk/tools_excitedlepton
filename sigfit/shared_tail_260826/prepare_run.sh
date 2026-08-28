#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )); then
  printf 'Usage: %s [run-tag]\n' "$0" >&2
  exit 2
fi

SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
RUN_TAG=${1:-stage1_v1}
RUN_DIR=${SCRIPT_DIR}/runs/${RUN_TAG}
if [[ -e "${RUN_DIR}" ]]; then
  printf 'Run directory already exists: %s\n' "${RUN_DIR}" >&2
  exit 1
fi

mkdir -p "${RUN_DIR}/logs" "${RUN_DIR}/results"
cat >"${RUN_DIR}/starts.txt" <<'EOF'
final
legacy
low_n
high_n
EOF

cat >"${RUN_DIR}/shared_tail.sub" <<EOF
universe = vanilla
executable = ${SCRIPT_DIR}/run_fit_job.sh
arguments = \$(start) ${RUN_DIR} ${SCRIPT_DIR}
output = ${RUN_DIR}/logs/\$(start).out
error = ${RUN_DIR}/logs/\$(start).err
log = ${RUN_DIR}/logs/condor.log
request_cpus = 1
request_memory = 3000MB
+JobBatchName = "sig_tail18e"
queue start from ${RUN_DIR}/starts.txt
EOF

cat >"${RUN_DIR}/submit_workflow.sh" <<EOF
#!/usr/bin/env bash
set -euo pipefail
cd "${RUN_DIR}"
condor_submit shared_tail.sub
EOF
chmod +x "${RUN_DIR}/submit_workflow.sh"

printf 'Prepared %s\n' "${RUN_DIR}"
printf 'Submit with:\n  cd %q && ./submit_workflow.sh\n' "${RUN_DIR}"
printf 'Summarize after all four jobs finish:\n  python3 %q %q\n' \
  "${SCRIPT_DIR}/summarize.py" "${RUN_DIR}"
