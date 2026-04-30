#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  bkgMCfit/run_bkg_fit.sh --mode mc|data --yearch 2017e --fitfn Dijet2 [--visual-error 1] [--fit-quality 1]
  bkgMCfit/run_bkg_fit.sh --preset mc-default|data-default|data-full

Modes:
  mc      fit weighted background MC lists: list_17e3, list_17m3, list_18e3, list_18m3
  data    fit data control lists: data10_17e, data10_17m, data10_18e, data10_18m

Environment overrides:
  LLGM_BKGMCFIT_INPUT_DIR    input list directory, default bkgMCfit/input_lists
  LLGM_BKGMCFIT_OUTPUT_DIR   plot output directory, default bkgMCfit/plots
EOF
}

mode=""
yearch=""
fitfn=""
visual_error=1
fit_quality=1
preset=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode) mode="$2"; shift 2 ;;
    --yearch) yearch="$2"; shift 2 ;;
    --fitfn) fitfn="$2"; shift 2 ;;
    --visual-error) visual_error="$2"; shift 2 ;;
    --fit-quality) fit_quality="$2"; shift 2 ;;
    --preset) preset="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

run_one() {
  local run_mode="$1"
  local run_yearch="$2"
  local run_fitfn="$3"
  local macro

  case "$run_mode" in
    mc) macro="bkgMCfit/fit_bkgmc_unbin_likelihood_forEXONH_fitquality_param.C" ;;
    data) macro="bkgMCfit/fit_bkgmc_unbin_likelihood_forEXONH_fitquality_forData.C" ;;
    *) echo "Invalid mode: ${run_mode}" >&2; exit 2 ;;
  esac

  echo "[bkgMCfit] ${run_mode} ${run_yearch} ${run_fitfn} visual=${visual_error} fitq=${fit_quality}"
  root -l -b -q "${macro}(\"${run_yearch}\",\"${run_fitfn}\",${visual_error},${fit_quality})"
}

if [[ -n "${preset}" ]]; then
  case "${preset}" in
    mc-default)
      for yc in 2017e 2017m; do
        for fn in Dijet2 VVdijet2 Atlas2; do
          run_one mc "${yc}" "${fn}"
        done
      done
      ;;
    data-default)
      for yc in 2017e 2017m; do
        for fn in Dijet2 VVdijet2 Atlas2; do
          run_one data "${yc}" "${fn}"
        done
      done
      ;;
    data-full)
      for yc in 2017e 2017m 2018e 2018m; do
        for fn in Dijet1 Dijet2 Dijet3 VVdijet1 VVdijet2 VVdijet3 Atlas1 Atlas2 Atlas3 expow1 expow2 expow3; do
          run_one data "${yc}" "${fn}"
        done
      done
      ;;
    *)
      echo "Unknown preset: ${preset}" >&2
      usage
      exit 2
      ;;
  esac
  exit 0
fi

if [[ -z "${mode}" || -z "${yearch}" || -z "${fitfn}" ]]; then
  usage
  exit 2
fi

run_one "${mode}" "${yearch}" "${fitfn}"
