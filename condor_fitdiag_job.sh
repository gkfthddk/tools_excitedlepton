#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 9 ]]; then
  echo "Usage: $0 <cards_dir> <toys_dir> <out_dir> <tag> <toys> <mass> <model> <exp> <cmssw_base>" >&2
  exit 2
fi

CARDS_DIR="$1"
TOYS_DIR="$2"
OUT_DIR="$3"
TAG="$4"
TOYS="$5"
MASS="$6"
MODEL="$7"
EXP="$8"
CMSSW_BASE="$9"

echo "Job args: cards=${CARDS_DIR} toys=${TOYS_DIR} out=${OUT_DIR} tag=${TAG} toys=${TOYS} mass=${MASS} model=${MODEL} exp=${EXP}"

if [[ ! -d "${CMSSW_BASE}" ]]; then
  echo "Missing CMSSW base: ${CMSSW_BASE}" >&2
  exit 2
fi

cd "${CMSSW_BASE}"
if [[ -z "${SCRAM_ARCH:-}" ]]; then
  eval "$(scramv1 runtime -sh)"
fi

if [[ ! -d "${CARDS_DIR}" ]]; then
  echo "Missing cards dir: ${CARDS_DIR}" >&2
  exit 2
fi

mkdir -p "${OUT_DIR}"
cd "${CARDS_DIR}"

card="bias-shapes-Mllg-${MASS}.txt"
if [[ ! -f "${card}" ]]; then
  echo "Skip: missing ${card}"
  exit 0
fi

toys_file="${TOYS_DIR}/higgsCombine${TAG}_${MODEL}_${EXP}s${MASS}.GenerateOnly.mH120.root"
if [[ ! -f "${toys_file}" ]]; then
  alt_toys="${TOYS_DIR}/higgsCombine${TAG}_${MODEL}_${EXP}s${MASS}.GenerateOnly.mH120.123456.root"
  if [[ -f "${alt_toys}" ]]; then
    toys_file="${alt_toys}"
  else
    echo "Skip: missing toys ${toys_file}"
    exit 0
  fi
fi

if [[ "${EXP}" -eq 0 ]]; then
  rmin=0
else
  rmin=-5
fi
rmax=10

case "${MODEL}" in
  dijet) fit_indices=(1 2) ;;
  vv) fit_indices=(0 2) ;;
  atlas) fit_indices=(0 1) ;;
  *) echo "Unknown model: ${MODEL}" >&2; exit 2 ;;
esac

declare -A fit_labels=(
  [0]="Dijet"
  [1]="VV"
  [2]="Atlas"
)

base="${TAG}${MODEL}${EXP}sM${MASS}"

cmd=(combine "${card}" -M FitDiagnostics \
  --setParameters myIndex=-1 \
  --toysFile "${toys_file}" \
  -t "${TOYS}" \
  --rMin "${rmin}" --rMax "${rmax}" \
  --freezeParameters pdf_index \
  --cminDefaultMinimizerStrategy=0 \
  -n "${base}Envelope")
echo "Running: ${cmd[*]}"
"${cmd[@]}"

out_env="higgsCombine${base}Envelope.FitDiagnostics.mH120.root"
if [[ ! -f "${out_env}" ]]; then
  alt_env="higgsCombine${base}Envelope.FitDiagnostics.mH120.123456.root"
  if [[ -f "${alt_env}" ]]; then
    out_env="${alt_env}"
  fi
fi
if [[ -f "${out_env}" ]]; then
  mv "${out_env}" "${OUT_DIR}/"
else
  echo "Missing output: higgsCombine${base}Envelope.FitDiagnostics.mH120(.123456).root" >&2
fi

for idx in "${fit_indices[@]}"; do
  label="${fit_labels[$idx]}"
  cmd=(combine "${card}" -M FitDiagnostics \
    --setParameters "pdf_index=${idx}" \
    --toysFile "${toys_file}" \
    -t "${TOYS}" \
    --rMin "${rmin}" --rMax "${rmax}" \
    --freezeParameters pdf_index \
    --cminDefaultMinimizerStrategy=0 \
    -n "${base}${label}")
  echo "Running: ${cmd[*]}"
  "${cmd[@]}"

  out_fit="higgsCombine${base}${label}.FitDiagnostics.mH120.root"
  if [[ ! -f "${out_fit}" ]]; then
    alt_fit="higgsCombine${base}${label}.FitDiagnostics.mH120.123456.root"
    if [[ -f "${alt_fit}" ]]; then
      out_fit="${alt_fit}"
    fi
  fi
  if [[ -f "${out_fit}" ]]; then
    mv "${out_fit}" "${OUT_DIR}/"
  else
    echo "Missing output: higgsCombine${base}${label}.FitDiagnostics.mH120(.123456).root" >&2
  fi
done
