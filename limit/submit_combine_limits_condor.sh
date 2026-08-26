#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: submit_combine_limits_condor.sh [options]

Options:
  --channel eeg|mmg|all  Channels to submit (default: all)
  --mass N                Submit only the exact mass N (default: all masses)
  --input-base DIR       Base containing combined_v5/{eeg,mmg}
  --output-base DIR      Base for outputs_v5/{eeg,mmg}
  --batch-name NAME      Condor batch name (default: llgm_limits_v5)
  --skip-existing        Do not queue nonempty existing ROOT outputs
  --dry-run              Generate manifest/submission files without submitting
  -h, --help             Show this help
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PRODUCTION_DIR="${SCRIPT_DIR}/AN260710_limit_20260710"
CHANNEL="all"
MASS_FILTER=""
INPUT_BASE="${PRODUCTION_DIR}/combined_v5"
OUTPUT_BASE="${PRODUCTION_DIR}/outputs_v5"
BATCH_NAME="llgm_limits_v5"
SKIP_EXISTING=0
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --channel)
      CHANNEL="$2"
      shift 2
      ;;
    --mass)
      MASS_FILTER="$2"
      shift 2
      ;;
    --input-base)
      INPUT_BASE="$2"
      shift 2
      ;;
    --output-base)
      OUTPUT_BASE="$2"
      shift 2
      ;;
    --batch-name)
      BATCH_NAME="$2"
      shift 2
      ;;
    --skip-existing)
      SKIP_EXISTING=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 2
      ;;
  esac
done

case "${CHANNEL}" in
  all) CHANNELS=(eeg mmg) ;;
  eeg|mmg) CHANNELS=("${CHANNEL}") ;;
  *)
    echo "Unsupported channel: ${CHANNEL}" >&2
    exit 2
    ;;
esac

if [[ -n "${MASS_FILTER}" && ! "${MASS_FILTER}" =~ ^[0-9]+$ ]]; then
  echo "Mass must be an integer: ${MASS_FILTER}" >&2
  exit 2
fi

if [[ ! -d "${INPUT_BASE}" ]]; then
  echo "Missing input base directory: ${INPUT_BASE}" >&2
  exit 1
fi
INPUT_BASE="$(cd "${INPUT_BASE}" && pwd)"
mkdir -p "${OUTPUT_BASE}"
OUTPUT_BASE="$(cd "${OUTPUT_BASE}" && pwd)"

CONDOR_DIR="${OUTPUT_BASE}/condor"
CONDOR_LOG_DIR="${CONDOR_DIR}/logs"
JOBS_FILE="${CONDOR_DIR}/jobs.tsv"
SUBMIT_FILE="${CONDOR_DIR}/combine_limits.sub"
mkdir -p "${CONDOR_LOG_DIR}"
: > "${JOBS_FILE}"

job_count=0
shopt -s nullglob
for channel in "${CHANNELS[@]}"; do
  input_dir="${INPUT_BASE}/${channel}"
  output_dir="${OUTPUT_BASE}/${channel}"
  if [[ ! -d "${input_dir}" ]]; then
    echo "Missing channel input directory: ${input_dir}" >&2
    exit 1
  fi
  mkdir -p "${output_dir}/logs"
  cards=("${input_dir}/combine_${channel}_"*.txt)
  if (( ${#cards[@]} == 0 )); then
    echo "No combine_${channel}_*.txt cards found in ${input_dir}" >&2
    exit 1
  fi
  for card in "${cards[@]}"; do
    filename="$(basename "${card}")"
    mass="${filename#combine_${channel}_}"
    mass="${mass%.txt}"
    if [[ ! "${mass}" =~ ^[0-9]+$ ]]; then
      echo "Cannot extract integer mass from ${card}" >&2
      exit 1
    fi
    if [[ -n "${MASS_FILTER}" && "${mass}" != "${MASS_FILTER}" ]]; then
      continue
    fi
    output="${output_dir}/higgsCombineTest.AsymptoticLimits.${channel}${mass}.root"
    if (( SKIP_EXISTING == 1 )) && [[ -s "${output}" ]]; then
      continue
    fi
    printf '%s\t%s\t%s\t%s\n' \
      "${channel}" "${mass}" "${input_dir}" "${output_dir}" >> "${JOBS_FILE}"
    ((job_count += 1))
  done
done

if (( job_count == 0 )); then
  echo "No jobs to submit. All selected outputs already exist."
  exit 0
fi

cat > "${SUBMIT_FILE}" <<EOF
universe = vanilla
executable = ${SCRIPT_DIR}/run_combine_limit_condor_job.sh
batch_name = ${BATCH_NAME}
arguments = \$(CHANNEL) \$(MASS) \$(INPUT_DIR) \$(OUTPUT_DIR)
output = ${CONDOR_LOG_DIR}/\$(CHANNEL)_\$(MASS).out
error = ${CONDOR_LOG_DIR}/\$(CHANNEL)_\$(MASS).err
log = ${CONDOR_LOG_DIR}/\$(CHANNEL)_\$(MASS).log
request_cpus = 1
request_memory = 2500
request_disk = 2000
getenv = True
should_transfer_files = NO
notification = Never
on_exit_hold = (ExitBySignal == True) || (ExitCode != 0)
queue CHANNEL MASS INPUT_DIR OUTPUT_DIR from ${JOBS_FILE}
EOF

echo "Prepared ${job_count} jobs"
echo "Job manifest: ${JOBS_FILE}"
echo "Submit file:  ${SUBMIT_FILE}"

if (( DRY_RUN == 1 )); then
  echo "Dry run only. Submit with:"
  echo "  condor_submit ${SUBMIT_FILE}"
  exit 0
fi

if ! command -v condor_submit >/dev/null 2>&1; then
  echo "condor_submit is not available in PATH" >&2
  exit 1
fi
cd "${TOOLS_DIR}"
condor_submit "${SUBMIT_FILE}"
