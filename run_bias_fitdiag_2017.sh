#!/usr/bin/env bash
set -uo pipefail

CARDS_DIR="bias_workspaces_17e"
TOYS_DIR="bias_workspaces_17e"
OUT_DIR="bias_workspaces_17e"
TAG="17e"
TOYS=1000
WORK_DIR="$(pwd)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cards-dir)
      CARDS_DIR="$2"
      shift 2
      ;;
    --toys-dir)
      TOYS_DIR="$2"
      shift 2
      ;;
    --out-dir)
      OUT_DIR="$2"
      shift 2
      ;;
    --tag)
      TAG="$2"
      shift 2
      ;;
    --toys)
      TOYS="$2"
      shift 2
      ;;
    --work-dir)
      WORK_DIR="$2"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

case "${CARDS_DIR}" in
  /*) ;;
  *) CARDS_DIR="${WORK_DIR}/${CARDS_DIR}" ;;
esac
case "${TOYS_DIR}" in
  /*) ;;
  *) TOYS_DIR="${WORK_DIR}/${TOYS_DIR}" ;;
esac
case "${OUT_DIR}" in
  /*) ;;
  *) OUT_DIR="${WORK_DIR}/${OUT_DIR}" ;;
esac

mkdir -p "${OUT_DIR}"
ORIG_DIR=$(pwd)
cd "${CARDS_DIR}"

models=("dijet" "vv" "atlas")
expecteds=(2 1 0)

declare -A fit_labels=(
  [0]="Dijet"
  [1]="VV"
  [2]="Atlas"
)

for mass in {250..5000..250}; do
  card="bias-shapes-Mllg-${mass}.txt"
  if [[ ! -f "${card}" ]]; then
    echo "Skip mass ${mass}: missing ${card}"
    continue
  fi
  for model in "${models[@]}"; do
    case "${model}" in
      dijet) fit_indices=(1 2) ;;
      vv) fit_indices=(0 2) ;;
      atlas) fit_indices=(0 1) ;;
      *) echo "Unknown model: ${model}" >&2; exit 1 ;;
    esac
    for exp in "${expecteds[@]}"; do
      toys_file="${TOYS_DIR}/higgsCombine${TAG}_${model}_${exp}s${mass}.GenerateOnly.mH120.root"
      if [[ ! -f "${toys_file}" ]]; then
        alt_toys="${TOYS_DIR}/higgsCombine${TAG}_${model}_${exp}s${mass}.GenerateOnly.mH120.123456.root"
        if [[ -f "${alt_toys}" ]]; then
          toys_file="${alt_toys}"
        else
          echo "Skip toys ${toys_file}: not found"
          continue
        fi
      fi
      if [[ "${exp}" -eq 0 ]]; then
        rmin=0
      else
        rmin=-5
      fi
      rmax=10

      base="${TAG}${model}${exp}sM${mass}"
      echo "FitDiagnostics ${base} (Envelope)"
      cmd=(combine "${card}" -M FitDiagnostics \
        --setParameters myIndex=-1 \
        --toysFile "${toys_file}" \
        -t "${TOYS}" \
        --rMin "${rmin}" --rMax "${rmax}" \
        --freezeParameters pdf_index \
        --cminDefaultMinimizerStrategy=0 \
        -n "${base}Envelope")
      echo "Running: ${cmd[*]}"
      if ! "${cmd[@]}"; then
        echo "Failed: ${base}Envelope" >&2
        continue
      fi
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
        echo "FitDiagnostics ${base} (${label})"
        cmd=(combine "${card}" -M FitDiagnostics \
          --setParameters "pdf_index=${idx}" \
          --toysFile "${toys_file}" \
          -t "${TOYS}" \
          --rMin "${rmin}" --rMax "${rmax}" \
          --freezeParameters pdf_index \
          --cminDefaultMinimizerStrategy=0 \
          -n "${base}${label}")
        echo "Running: ${cmd[*]}"
        if ! "${cmd[@]}"; then
          echo "Failed: ${base}${label}" >&2
          continue
        fi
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
    done
  done
done

cd "${ORIG_DIR}"
