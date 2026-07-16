#!/usr/bin/env bash
# Builds limit datacards (y2017e/y2018e and combined) for the AsymptoticLimits workflow.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: make_datacards_eeg_1718.sh [options]

Options:
  --out-dir DIR            Output directory for y2017<channel>_*.txt and y2018<channel>_*.txt
  --channel NAME           Output card channel tag (default: eeg)
  --sig-2017 FILE          sigseleff2017e_pdfsyst.txt path
  --sig-2018 FILE          sigseleff2018e_pdfsyst.txt path
  --ws-2017 DIR            Directory with workspace17e<MASS>.root
  --ws-2018 DIR            Directory with workspace18e<MASS>.root
  --signal-shape-syst FILE signal_shape_systematics.tsv path
  --no-signal-shape-syst   Do not use parametric scale shape + resolution lnN nuisances
  --signal-mean-syst FILE  signal_mean_lnN.tsv path
  --no-signal-mean-syst    Use the legacy fixed eg_scale lnN line
  --min-mass N             Minimum mass (default: 250)
  --max-mass N             Maximum mass (default: 6000)
  --step N                 Mass step (default: 250)
  -h, --help               Show this help
EOF
}

OUT_DIR="."
CHANNEL="eeg"
LEP_TAG="e"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SIG_2017="${LLGM_SIGEFF_2017E:-}"
SIG_2018="${LLGM_SIGEFF_2018E:-}"
WS_2017="${LLGM_LIMIT_WS_2017E:-}"
WS_2018="${LLGM_LIMIT_WS_2018E:-}"
SIGNAL_MEAN_SYST="${LLGM_SIGNAL_MEAN_SYST:-${SCRIPT_DIR}/signal_mean_lnN.tsv}"
SIGNAL_SHAPE_SYST="${LLGM_SIGNAL_SHAPE_SYST:-${SCRIPT_DIR}/signal_shape_systematics.tsv}"
USE_SIGNAL_SHAPE_SYST=1
USE_SIGNAL_MEAN_SYST=1
MIN_MASS=250
MAX_MASS=6000
STEP=250

abs_dir() {
  local path="$1"
  if [[ ! -d "${path}" ]]; then
    echo "Missing directory: ${path}" >&2
    exit 1
  fi
  (cd "${path}" && pwd -P)
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out-dir)
      OUT_DIR="$2"
      shift 2
      ;;
    --channel)
      CHANNEL="$2"
      shift 2
      ;;
    --sig-2017)
      SIG_2017="$2"
      shift 2
      ;;
    --sig-2018)
      SIG_2018="$2"
      shift 2
      ;;
    --ws-2017)
      WS_2017="$2"
      shift 2
      ;;
    --ws-2018)
      WS_2018="$2"
      shift 2
      ;;
    --signal-mean-syst)
      SIGNAL_MEAN_SYST="$2"
      USE_SIGNAL_MEAN_SYST=1
      shift 2
      ;;
    --signal-shape-syst)
      SIGNAL_SHAPE_SYST="$2"
      USE_SIGNAL_SHAPE_SYST=1
      shift 2
      ;;
    --no-signal-shape-syst)
      USE_SIGNAL_SHAPE_SYST=0
      shift
      ;;
    --no-signal-mean-syst)
      USE_SIGNAL_MEAN_SYST=0
      shift
      ;;
    --min-mass)
      MIN_MASS="$2"
      shift 2
      ;;
    --max-mass)
      MAX_MASS="$2"
      shift 2
      ;;
    --step)
      STEP="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

case "${CHANNEL}" in
  eeg)
    LEP_TAG="e"
    SIG_2017="${SIG_2017:-${SCRIPT_DIR}/sigseleff2017e_pdfsyst.txt}"
    SIG_2018="${SIG_2018:-${SCRIPT_DIR}/sigseleff2018e_pdfsyst.txt}"
    WS_2017="${WS_2017:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017e}"
    WS_2018="${WS_2018:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018e}"
    TRIG_2017="1.008"
    TRIG_2018="1.015"
    LEPSF_2017="1.047"
    LEPSF_2018="1.031"
    L1PREFIRING_2017="1.011"
    EG_SCALE_2017="1.01"
    EG_SCALE_2018="1.01"
    ;;
  mmg)
    LEP_TAG="m"
    SIG_2017="${SIG_2017:-${SCRIPT_DIR}/sigseleff2017m_pdfsyst.txt}"
    SIG_2018="${SIG_2018:-${SCRIPT_DIR}/sigseleff2018m_pdfsyst.txt}"
    WS_2017="${WS_2017:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017m}"
    WS_2018="${WS_2018:-/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018m}"
    TRIG_2017="1.005"
    TRIG_2018="1.004"
    LEPSF_2017="1.01"
    LEPSF_2018="1.01"
    L1PREFIRING_2017="1.006"
    EG_SCALE_2017="1.001"
    EG_SCALE_2018="1.001"
    ;;
  *)
    echo "Unsupported channel: ${CHANNEL}. Expected eeg or mmg." >&2
    exit 1
    ;;
esac

WS_2017="$(abs_dir "${WS_2017}")"
WS_2018="$(abs_dir "${WS_2018}")"

mkdir -p "${OUT_DIR}"

read_sig_arrays() {
  local sig_file="$1"
  local -n _masses="$2"
  local -n _rates="$3"
  local -n _pdfs="$4"
  local mass rate pdf
  if [[ ! -f "${sig_file}" ]]; then
    echo "Missing signal efficiency file: ${sig_file}" >&2
    exit 1
  fi
  while read -r mass _ _ _ rate pdf _; do
    [[ -z "${mass}" ]] && continue
    _masses+=( "${mass}" )
    _rates+=( "${rate}" )
    _pdfs+=( "${pdf}" )
  done < "${sig_file}"
}

signal_mean_line() {
  local year="$1"
  local mass="$2"
  local fallback="$3"
  local value
  if (( USE_SIGNAL_MEAN_SYST )) && [[ -f "${SIGNAL_MEAN_SYST}" ]]; then
    value="$(
      awk -v channel="${CHANNEL}" -v year="${year}" -v mass="${mass}" '
        /^[[:space:]]*#/ || NF < 10 { next }
        $1 == channel && $2 == year && int($3) == int(mass) { value = $10 }
        END { if (value != "") print value }
      ' "${SIGNAL_MEAN_SYST}"
    )"
    if [[ -n "${value}" ]]; then
      echo "sig_mean_${year}    lnN      ${value}     -"
      return
    fi
  fi
  echo "eg_scale_${year}    lnN      ${fallback}     -"
}

signal_shape_lines() {
  local year="$1"
  local mass="$2"
  local values egm_res muo_res
  values="$(
    awk -v channel="${CHANNEL}" -v year="${year}" -v mass="${mass}" '
      /^[[:space:]]*#/ || NF < 10 { next }
      $1 == channel && $2 == year && int($3) == int(mass) {
        print $8, $9
        found = 1
      }
      END { if (!found) exit 1 }
    ' "${SIGNAL_SHAPE_SYST}"
  )" || {
    echo "Missing signal shape systematic row for ${CHANNEL} ${year} mass ${mass}" >&2
    exit 1
  }
  read -r egm_res muo_res <<< "${values}"
  echo "egm_scale_${year}    param    0    1"
  echo "egm_res_${year}      lnN      ${egm_res}     -"
  if [[ "${CHANNEL}" == "mmg" ]]; then
    echo "muo_scale_${year}    param    0    1"
    echo "muo_res_${year}      lnN      ${muo_res}     -"
  fi
}

signal_systematic_lines() {
  local year="$1"
  local mass="$2"
  local fallback="$3"
  if (( USE_SIGNAL_SHAPE_SYST )) && [[ -f "${SIGNAL_SHAPE_SYST}" ]]; then
    signal_shape_lines "${year}" "${mass}"
    return
  fi
  signal_mean_line "${year}" "${mass}" "${fallback}"
}

write_datacard_2017() {
  local mass="$1"
  local idx="$2"
  local rate="$3"
  local pdf="$4"
  local out="${OUT_DIR}/y2017${CHANNEL}_${mass}.txt"
  local sig_mean_syst
  sig_mean_syst="$(signal_systematic_lines 2017 "${mass}" "${EG_SCALE_2017}")"
  cat > "${out}" <<EOF
imax 1
jmax 1
kmax *
---------------
shapes signal       ${CHANNEL}  ${WS_2017}/workspace17${LEP_TAG}${mass}.root workspace:signal
shapes background   ${CHANNEL}  ${WS_2017}/workspace17${LEP_TAG}${mass}.root workspace:roomultipdf
shapes data_obs     ${CHANNEL}  ${WS_2017}/workspace17${LEP_TAG}${mass}.root workspace:data
---------------
bin ${CHANNEL}
observation -1
------------------------------
bin             ${CHANNEL}          ${CHANNEL}
process         signal     background
process         0          1
rate            ${rate}	   1
--------------------------------
lumi_2017        lnN      1.0222     -
pdf_2017          lnN      ${pdf}     -
pu_2017				lnN		1.01	-
phoid_2017      lnN      1.043     -
trigsf_2017    lnN      ${TRIG_2017}     -
lepsf_2017		lnN      ${LEPSF_2017}     -
L1prefiring_2017    lnN     ${L1PREFIRING_2017}     -
${sig_mean_syst}
EOF
}

write_datacard_2018() {
  local mass="$1"
  local idx="$2"
  local rate="$3"
  local pdf="$4"
  local out="${OUT_DIR}/y2018${CHANNEL}_${mass}.txt"
  local sig_mean_syst
  sig_mean_syst="$(signal_systematic_lines 2018 "${mass}" "${EG_SCALE_2018}")"
  cat > "${out}" <<EOF
imax 1
jmax 1
kmax *
---------------
shapes signal       ${CHANNEL}  ${WS_2018}/workspace18${LEP_TAG}${mass}.root workspace:signal
shapes background   ${CHANNEL}  ${WS_2018}/workspace18${LEP_TAG}${mass}.root workspace:roomultipdf
shapes data_obs     ${CHANNEL}  ${WS_2018}/workspace18${LEP_TAG}${mass}.root workspace:data
---------------
bin ${CHANNEL}
observation -1
------------------------------
bin             ${CHANNEL}          ${CHANNEL}
process         signal     background
process         0          1
rate            ${rate}	   1
--------------------------------
lumi_2018        lnN      1.0249     -
pdf_2018          lnN      ${pdf}     -
pu_2018				lnN		1.01	-
phoid_2018      lnN      1.031     -
trigsf_2018    lnN      ${TRIG_2018}     -
lepsf_2018		lnN      ${LEPSF_2018}     -
${sig_mean_syst}
EOF
}

echo "Using sig 2017: ${SIG_2017}"
echo "Using sig 2018: ${SIG_2018}"
echo "Output dir: ${OUT_DIR}"
echo "Channel tag: ${CHANNEL}"
if (( USE_SIGNAL_SHAPE_SYST )) && [[ -f "${SIGNAL_SHAPE_SYST}" ]]; then
  echo "Using signal shape syst: ${SIGNAL_SHAPE_SYST}"
elif (( USE_SIGNAL_MEAN_SYST )) && [[ -f "${SIGNAL_MEAN_SYST}" ]]; then
  echo "Using signal mean syst: ${SIGNAL_MEAN_SYST}"
else
  echo "Using legacy fixed eg_scale lnN values"
fi

declare -a masses_17 rates_17 pdfs_17 masses_18 rates_18 pdfs_18
read_sig_arrays "${SIG_2017}" masses_17 rates_17 pdfs_17
read_sig_arrays "${SIG_2018}" masses_18 rates_18 pdfs_18

idx=0
len17=${#masses_17[@]}
len18=${#masses_18[@]}
max_points=$len17
for n in "$len18"; do
  if (( n < max_points )); then
    max_points=$n
  fi
done
if (( len17 != len18 )); then
  echo "Warning: sig files have different mass counts; using ${max_points} matched entries." >&2
fi
for ((idx=0; idx<max_points; idx++)); do
  mass="${masses_17[idx]}"
  if [[ "${mass}" != "${masses_18[idx]}" ]]; then
    echo "Mass mismatch at row $((idx + 1)): 2017=${mass}, 2018=${masses_18[idx]}" >&2
    exit 1
  fi
  if (( mass < MIN_MASS || mass > MAX_MASS )); then
    continue
  fi
  if (( (mass - MIN_MASS) % STEP != 0 )); then
    continue
  fi
  write_datacard_2017 "${mass}" "${idx}" "${rates_17[idx]}" "${pdfs_17[idx]}"
  write_datacard_2018 "${mass}" "${idx}" "${rates_18[idx]}" "${pdfs_18[idx]}"
done
