#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"
export BIAS_WORKSPACE_DIR="${SCRIPT_DIR}"

find fitdiag -maxdepth 1 -type f -name 'fitDiagnostics18edijet0sM*.root' ! -name '*_debug.root' ! -name '*_s1.root' ! -name '*_s1_nohesse.root' ! -name '*_nohesse.root' | sort > 18edijet0s
root -b -q -l '../drawR.C("18edijet0s")'
find fitdiag -maxdepth 1 -type f -name 'fitDiagnostics18edijet1sM*.root' ! -name '*_debug.root' ! -name '*_s1.root' ! -name '*_s1_nohesse.root' ! -name '*_nohesse.root' | sort > 18edijet1s
root -b -q -l '../drawR.C("18edijet1s")'
find fitdiag -maxdepth 1 -type f -name 'fitDiagnostics18edijet2sM*.root' ! -name '*_debug.root' ! -name '*_s1.root' ! -name '*_s1_nohesse.root' ! -name '*_nohesse.root' | sort > 18edijet2s
root -b -q -l '../drawR.C("18edijet2s")'
