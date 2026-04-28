#!/usr/bin/env bash
set -uo pipefail

WORK_DIR="$(pwd)"
CARDS_DIR="bias_workspaces_17e"
OUT_DIR="bias_workspaces_17e"
TAG="17e"
TOYS=1000
WORKSPACE_DIR="bias_workspaces_17e"
WORKSPACE_PREFIX="workspace17e"
WORKSPACE_SOURCE_PREFIX="workspace17Estar"

if [[ -z "${SCRAM_ARCH:-}" ]]; then
  echo "ERROR: SCRAM_ARCH is not set. Did you run the CMSSW runtime?" >&2
  echo "Fix:" >&2
  echo "  cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src" >&2
  echo "  eval \"\$(scramv1 runtime -sh)\"" >&2
  echo "  cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools" >&2
  exit 2
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cards-dir)
      CARDS_DIR="$2"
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
    --workspace-dir)
      WORKSPACE_DIR="$2"
      shift 2
      ;;
    --workspace-prefix)
      WORKSPACE_PREFIX="$2"
      shift 2
      ;;
    --workspace-source-prefix)
      WORKSPACE_SOURCE_PREFIX="$2"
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
case "${OUT_DIR}" in
  /*) ;;
  *) OUT_DIR="${WORK_DIR}/${OUT_DIR}" ;;
esac
case "${WORKSPACE_DIR}" in
  "") ;;
  /*) ;;
  *) WORKSPACE_DIR="${WORK_DIR}/${WORKSPACE_DIR}" ;;
esac

mkdir -p "${OUT_DIR}"
CARDS_DIR=$(cd "${CARDS_DIR}" && pwd)
OUT_DIR=$(cd "${OUT_DIR}" && pwd)

ORIG_DIR=$(pwd)
cd "${CARDS_DIR}"

models=("dijet" "vv" "atlas")
indices=(0 1 2)
expecteds=(2 1 0)

for mass in {250..5000..250}; do
  card="bias-shapes-Mllg-${mass}.txt"
  if [[ ! -f "${card}" ]]; then
    echo "Skip mass ${mass}: missing ${card}"
    continue
  fi
  if [[ -n "${WORKSPACE_DIR}" ]]; then
    ws_src="${WORKSPACE_DIR}/${WORKSPACE_PREFIX}${mass}.root"
    if [[ ! -f "${ws_src}" && -n "${WORKSPACE_SOURCE_PREFIX}" ]]; then
      ws_src="${WORKSPACE_DIR}/${WORKSPACE_SOURCE_PREFIX}${mass}.root"
    fi
    ws_dst="${WORKSPACE_PREFIX}${mass}.root"
    if [[ -f "${ws_src}" ]]; then
      ln -sf "${ws_src}" "${ws_dst}"
    else
      echo "Skip mass ${mass}: missing workspace ${ws_src}" >&2
      continue
    fi
  fi
  for idx_i in "${!indices[@]}"; do
    idx="${indices[$idx_i]}"
    model="${models[$idx_i]}"
    for exp in "${expecteds[@]}"; do
      name="${TAG}_${model}_${exp}s${mass}"
      cmd=(combine "${card}" -M GenerateOnly \
        --setParameters "pdf_index=${idx}" \
        --freezeParameters pdf_index \
        --toysFrequentist -t "${TOYS}" \
        --expectSignal "${exp}" \
        --saveToys \
        -n "${name}")
      echo "Running: ${cmd[*]}"
      if ! "${cmd[@]}"; then
        echo "Failed: ${name}" >&2
        continue
      fi
      if [[ -f "higgsCombine${name}.GenerateOnly.mH120.root" ]]; then
        mv "higgsCombine${name}.GenerateOnly.mH120.root" "${OUT_DIR}/"
      else
        echo "Missing output: higgsCombine${name}.GenerateOnly.mH120.root" >&2
      fi
    done
  done
done

cd "${ORIG_DIR}"
