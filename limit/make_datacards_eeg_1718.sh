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
  --min-mass N             Minimum mass (default: 250)
  --max-mass N             Maximum mass (default: 6000)
  --step N                 Mass step (default: 250)
  -h, --help               Show this help
EOF
}

OUT_DIR="."
CHANNEL="eeg"
LEP_TAG="e"
SIG_2017="${LLGM_SIGEFF_2017E:-${HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/MakeInputFiles/sigseleff2017e_pdfsyst.txt}"
SIG_2018="${LLGM_SIGEFF_2018E:-${HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/MakeInputFiles/sigseleff2018e_pdfsyst.txt}"
WS_2017="${LLGM_LIMIT_WS_2017E:-${HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/230621_limit_updates/2017e}"
WS_2018="${LLGM_LIMIT_WS_2018E:-${HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/230621_limit_updates/2018e}"
MIN_MASS=250
MAX_MASS=6000
STEP=250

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

mkdir -p "${OUT_DIR}"

read_sig_arrays() {
  local sig_file="$1"
  local -n _ar5="$2"
  local -n _ar6="$3"
  local a5 a6
  if [[ ! -f "${sig_file}" ]]; then
    echo "Missing signal efficiency file: ${sig_file}" >&2
    exit 1
  fi
  a5=$(awk '{print $5}' "${sig_file}")
  a6=$(awk '{print $6}' "${sig_file}")
  _ar5=( $a5 )
  _ar6=( $a6 )
}

write_datacard_2017() {
  local mass="$1"
  local idx="$2"
  local rate="$3"
  local pdf="$4"
  local out="${OUT_DIR}/y2017${CHANNEL}_${mass}.txt"
  cat > "${out}" <<EOF
imax 1
jmax 1
kmax 8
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
lumi_2017        lnN      1.023     -
pdf_2017          lnN      ${pdf}     -
pu_2017				lnN		1.01	-
phoid_2017      lnN      1.043     -
trigsf_2017    lnN      1.008     -
lepsf_2017		lnN      1.047     -
L1prefiring_2017    lnN     1.011     -
eg_scale_2017    lnN      1.01     -
EOF
}

write_datacard_2018() {
  local mass="$1"
  local idx="$2"
  local rate="$3"
  local pdf="$4"
  local out="${OUT_DIR}/y2018${CHANNEL}_${mass}.txt"
  cat > "${out}" <<EOF
imax 1
jmax 1
kmax 7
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
lumi_2018        lnN      1.025     -
pdf_2018          lnN      ${pdf}     -
pu_2018				lnN		1.01	-
phoid_2018      lnN      1.031     -
trigsf_2018    lnN      1.015     -
lepsf_2018		lnN      1.031     -
eg_scale_2018    lnN      1.01     -
EOF
}

echo "Using sig 2017: ${SIG_2017}"
echo "Using sig 2018: ${SIG_2018}"
echo "Output dir: ${OUT_DIR}"
echo "Channel tag: ${CHANNEL}"

declare -a ar5_17 ar6_17 ar5_18 ar6_18
read_sig_arrays "${SIG_2017}" ar5_17 ar6_17
read_sig_arrays "${SIG_2018}" ar5_18 ar6_18

idx=0
total=$(( (MAX_MASS - MIN_MASS) / STEP + 1 ))
len17=${#ar5_17[@]}
len18=${#ar5_18[@]}
len17_pdf=${#ar6_17[@]}
len18_pdf=${#ar6_18[@]}
max_points=$total
for n in "$len17" "$len18" "$len17_pdf" "$len18_pdf"; do
  if (( n < max_points )); then
    max_points=$n
  fi
done
if (( max_points < total )); then
  echo "Warning: only ${max_points} mass points available in sig files; truncating." >&2
fi
for ((idx=0; idx<max_points; idx++)); do
  mass=$((MIN_MASS + STEP * idx))
  write_datacard_2017 "${mass}" "${idx}" "${ar5_17[idx]}" "${ar6_17[idx]}"
  write_datacard_2018 "${mass}" "${idx}" "${ar5_18[idx]}" "${ar6_18[idx]}"
done
