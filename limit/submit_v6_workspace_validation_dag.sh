#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: submit_v6_workspace_validation_dag.sh [--submit] [--force-dag]

Prepare an 88-node DAG for the full v6 candidate background fit/domain audit.
By default the script only writes the DAG files. Use --submit to submit it.
EOF
}

SUBMIT=0
FORCE_DAG=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --submit) SUBMIT=1; shift ;;
    --force-dag) FORCE_DAG=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
INPUT_BASE="${PRODUCTION_DIR}/shape_workspaces_v5"
OUTPUT_BASE="${PRODUCTION_DIR}/shape_workspaces_v6_candidate_atlas2m0p2"
DAG_DIR="${PRODUCTION_DIR}/v6_workspace_validation_dag_atlas2m0p2"
AUDIT_PARTS_DIR="${DAG_DIR}/audit_parts"
LOG_DIR="${DAG_DIR}/logs"
DAG_FILE="${DAG_DIR}/workflow.dag"

mkdir -p "${AUDIT_PARTS_DIR}" "${LOG_DIR}"

for year_channel in 2017e 2018e 2017m 2018m; do
  case "${year_channel}" in
    2017e) tag="17e" ;;
    2018e) tag="18e" ;;
    2017m) tag="17m" ;;
    2018m) tag="18m" ;;
  esac
  count="$(find "${INPUT_BASE}/${year_channel}" -maxdepth 1 -type f -name "workspace${tag}*.root" | wc -l)"
  if [[ "${count}" -ne 22 ]]; then
    echo "Expected 22 v5 source workspaces for ${year_channel}, found ${count}" >&2
    exit 1
  fi
done

cat > "${DAG_DIR}/workspace.sub" <<EOF
universe = vanilla
executable = ${SCRIPT_DIR}/run_v6_workspace_validation_job.sh
arguments = \$(YEAR_CHANNEL) \$(MASS) ${INPUT_BASE} ${OUTPUT_BASE} ${AUDIT_PARTS_DIR}
batch_name = v6ws_\$(YEAR_CHANNEL)_m\$(MASS)
output = ${LOG_DIR}/workspace_\$(YEAR_CHANNEL)_\$(MASS).out
error = ${LOG_DIR}/workspace_\$(YEAR_CHANNEL)_\$(MASS).err
log = ${LOG_DIR}/workspace_\$(YEAR_CHANNEL)_\$(MASS).log
request_cpus = 1
request_memory = 2500
getenv = True
should_transfer_files = NO
queue
EOF

cat > "${DAG_DIR}/validate.sub" <<EOF
universe = vanilla
executable = ${SCRIPT_DIR}/run_v6_workspace_validation_finalize.sh
arguments = ${INPUT_BASE} ${OUTPUT_BASE} ${AUDIT_PARTS_DIR}
batch_name = v6ws_validate
output = ${LOG_DIR}/validate.out
error = ${LOG_DIR}/validate.err
log = ${LOG_DIR}/validate.log
request_cpus = 1
request_memory = 2500
getenv = True
should_transfer_files = NO
queue
EOF

MASS_GRID=()
for ((mass=250; mass<=5000; mass+=250)); do
  MASS_GRID+=("${mass}")
done
MASS_GRID+=(5500 6000)

: > "${DAG_FILE}"
parents=()
for year_channel in 2017e 2018e 2017m 2018m; do
  for mass in "${MASS_GRID[@]}"; do
    node="WS_${year_channel}_${mass}"
    parents+=("${node}")
    {
      printf 'JOB %s workspace.sub\n' "${node}"
      printf 'VARS %s YEAR_CHANNEL="%s" MASS="%s"\n' "${node}" "${year_channel}" "${mass}"
      printf 'RETRY %s 1\n' "${node}"
    } >> "${DAG_FILE}"
  done
done
{
  echo "JOB VALIDATE validate.sub"
  printf 'PARENT'
  printf ' %s' "${parents[@]}"
  echo " CHILD VALIDATE"
} >> "${DAG_FILE}"

echo "Prepared ${#parents[@]} workspace nodes plus FINAL validation in ${DAG_FILE}"
echo "Expected final outputs: 88 ROOT files and 264 passing audit rows"

if (( SUBMIT == 1 )); then
  cd "${DAG_DIR}"
  dag_args=(-batch-name llgm_v6_workspace_validation)
  if (( FORCE_DAG == 1 )); then
    dag_args+=(-force)
  fi
  condor_submit_dag "${dag_args[@]}" workflow.dag
else
  echo "Not submitted. Submit with:"
  echo "  ${SCRIPT_DIR}/submit_v6_workspace_validation_dag.sh --submit"
fi
