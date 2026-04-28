#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"
export BIAS_WORKSPACE_DIR="${SCRIPT_DIR}"

root -b -q -l '../medianpull_forEXONH.C("18edijet0s")'
root -b -q -l '../medianpull_forEXONH.C("18edijet1s")'
root -b -q -l '../medianpull_forEXONH.C("18edijet2s")'
