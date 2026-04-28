#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CARDS_DIR="${SCRIPT_DIR}/datacards"
TOYS_DIR="${SCRIPT_DIR}/toys"
FITDIAG_DIR="${SCRIPT_DIR}/fitdiag"
mkdir -p "${FITDIAG_DIR}"
cd "${FITDIAG_DIR}"

if [[ ! -f "../datacards/bias-shapes-Mllg-250.txt" ]]; then
  echo "Skip mass 250: missing ../datacards/bias-shapes-Mllg-250.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Envelope"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Dijet"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250VV"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Atlas"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Envelope"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Dijet"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250VV"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Atlas"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Envelope"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Dijet"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250VV"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Atlas"
    combine ../datacards/bias-shapes-Mllg-250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM250Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-500.txt" ]]; then
  echo "Skip mass 500: missing ../datacards/bias-shapes-Mllg-500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Envelope"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Dijet"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500VV"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Atlas"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Envelope"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Dijet"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500VV"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Atlas"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Envelope"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Dijet"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500VV"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Atlas"
    combine ../datacards/bias-shapes-Mllg-500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-750.txt" ]]; then
  echo "Skip mass 750: missing ../datacards/bias-shapes-Mllg-750.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Envelope"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Dijet"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750VV"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Atlas"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Envelope"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Dijet"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750VV"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Atlas"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Envelope"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Dijet"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750VV"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Atlas"
    combine ../datacards/bias-shapes-Mllg-750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM750Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1000.txt" ]]; then
  echo "Skip mass 1000: missing ../datacards/bias-shapes-Mllg-1000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s1000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM1000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Envelope"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM1000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Dijet"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM1000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000VV"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM1000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Atlas"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s1000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM1000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Envelope"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM1000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Dijet"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM1000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000VV"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM1000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Atlas"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s1000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM1000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Envelope"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM1000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Dijet"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM1000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000VV"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM1000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Atlas"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1000Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1250.txt" ]]; then
  echo "Skip mass 1250: missing ../datacards/bias-shapes-Mllg-1250.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s1250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM1250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Envelope"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM1250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Dijet"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM1250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250VV"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM1250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Atlas"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s1250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM1250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Envelope"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM1250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Dijet"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM1250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250VV"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM1250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Atlas"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s1250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM1250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Envelope"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM1250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Dijet"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM1250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250VV"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM1250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Atlas"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1250Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1500.txt" ]]; then
  echo "Skip mass 1500: missing ../datacards/bias-shapes-Mllg-1500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s1500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM1500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Envelope"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM1500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Dijet"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM1500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500VV"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM1500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Atlas"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s1500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM1500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Envelope"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM1500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Dijet"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM1500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500VV"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM1500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Atlas"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s1500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM1500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Envelope"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM1500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Dijet"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM1500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500VV"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM1500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Atlas"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1750.txt" ]]; then
  echo "Skip mass 1750: missing ../datacards/bias-shapes-Mllg-1750.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s1750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM1750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Envelope"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM1750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Dijet"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM1750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750VV"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM1750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM1750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Atlas"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM1750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s1750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM1750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Envelope"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM1750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Dijet"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM1750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750VV"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM1750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM1750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Atlas"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM1750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s1750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM1750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Envelope"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM1750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Dijet"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM1750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750VV"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM1750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM1750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Atlas"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM1750Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2000.txt" ]]; then
  echo "Skip mass 2000: missing ../datacards/bias-shapes-Mllg-2000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s2000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM2000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Envelope"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM2000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Dijet"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM2000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000VV"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM2000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Atlas"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s2000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM2000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Envelope"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM2000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Dijet"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM2000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000VV"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM2000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Atlas"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s2000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM2000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Envelope"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM2000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Dijet"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM2000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000VV"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM2000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Atlas"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2000Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2250.txt" ]]; then
  echo "Skip mass 2250: missing ../datacards/bias-shapes-Mllg-2250.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s2250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM2250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Envelope"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM2250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Dijet"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM2250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250VV"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM2250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Atlas"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s2250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM2250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Envelope"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM2250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Dijet"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM2250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250VV"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM2250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Atlas"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s2250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM2250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Envelope"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM2250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Dijet"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM2250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250VV"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM2250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Atlas"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2250Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2500.txt" ]]; then
  echo "Skip mass 2500: missing ../datacards/bias-shapes-Mllg-2500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s2500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM2500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Envelope"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM2500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Dijet"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM2500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500VV"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM2500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Atlas"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s2500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM2500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Envelope"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM2500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Dijet"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM2500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500VV"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM2500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Atlas"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s2500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM2500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Envelope"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM2500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Dijet"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM2500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500VV"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM2500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Atlas"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2750.txt" ]]; then
  echo "Skip mass 2750: missing ../datacards/bias-shapes-Mllg-2750.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s2750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM2750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Envelope"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM2750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Dijet"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM2750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750VV"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM2750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM2750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Atlas"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM2750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s2750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM2750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Envelope"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM2750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Dijet"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM2750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750VV"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM2750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM2750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Atlas"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM2750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s2750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM2750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Envelope"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM2750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Dijet"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM2750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750VV"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM2750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM2750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Atlas"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM2750Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3000.txt" ]]; then
  echo "Skip mass 3000: missing ../datacards/bias-shapes-Mllg-3000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s3000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM3000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Envelope"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM3000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Dijet"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM3000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000VV"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM3000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Atlas"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s3000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM3000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Envelope"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM3000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Dijet"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM3000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000VV"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM3000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Atlas"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s3000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM3000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Envelope"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM3000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Dijet"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM3000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000VV"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM3000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Atlas"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3000Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3250.txt" ]]; then
  echo "Skip mass 3250: missing ../datacards/bias-shapes-Mllg-3250.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s3250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM3250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Envelope"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM3250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Dijet"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM3250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250VV"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM3250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Atlas"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s3250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM3250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Envelope"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM3250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Dijet"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM3250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250VV"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM3250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Atlas"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s3250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM3250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Envelope"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM3250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Dijet"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM3250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250VV"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM3250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Atlas"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3250Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3500.txt" ]]; then
  echo "Skip mass 3500: missing ../datacards/bias-shapes-Mllg-3500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s3500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM3500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Envelope"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM3500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Dijet"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM3500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500VV"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM3500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Atlas"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s3500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM3500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Envelope"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM3500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Dijet"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM3500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500VV"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM3500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Atlas"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s3500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM3500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Envelope"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM3500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Dijet"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM3500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500VV"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM3500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Atlas"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3750.txt" ]]; then
  echo "Skip mass 3750: missing ../datacards/bias-shapes-Mllg-3750.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s3750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM3750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Envelope"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM3750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Dijet"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM3750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750VV"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM3750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM3750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Atlas"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM3750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s3750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM3750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Envelope"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM3750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Dijet"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM3750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750VV"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM3750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM3750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Atlas"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM3750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s3750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM3750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Envelope"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM3750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Dijet"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM3750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750VV"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM3750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM3750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Atlas"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM3750Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4000.txt" ]]; then
  echo "Skip mass 4000: missing ../datacards/bias-shapes-Mllg-4000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s4000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM4000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Envelope"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM4000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Dijet"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM4000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000VV"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM4000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Atlas"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s4000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM4000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Envelope"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM4000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Dijet"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM4000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000VV"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM4000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Atlas"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s4000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM4000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Envelope"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM4000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Dijet"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM4000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000VV"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM4000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Atlas"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4000Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4250.txt" ]]; then
  echo "Skip mass 4250: missing ../datacards/bias-shapes-Mllg-4250.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s4250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM4250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Envelope"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM4250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Dijet"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM4250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250VV"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM4250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Atlas"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s4250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM4250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Envelope"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM4250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Dijet"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM4250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250VV"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM4250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Atlas"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4250Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s4250: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM4250Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4250Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Envelope"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM4250Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4250Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Dijet"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM4250VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4250VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250VV"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM4250Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4250Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Atlas"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4250Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4500.txt" ]]; then
  echo "Skip mass 4500: missing ../datacards/bias-shapes-Mllg-4500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s4500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM4500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Envelope"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM4500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Dijet"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM4500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500VV"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM4500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Atlas"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s4500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM4500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Envelope"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM4500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Dijet"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM4500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500VV"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM4500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Atlas"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s4500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM4500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Envelope"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM4500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Dijet"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM4500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500VV"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM4500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Atlas"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4750.txt" ]]; then
  echo "Skip mass 4750: missing ../datacards/bias-shapes-Mllg-4750.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s4750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM4750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Envelope"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM4750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Dijet"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM4750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750VV"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM4750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM4750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Atlas"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM4750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s4750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM4750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Envelope"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM4750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Dijet"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM4750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750VV"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM4750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM4750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Atlas"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM4750Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s4750: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM4750Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4750Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Envelope"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM4750Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4750Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Dijet"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM4750VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4750VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750VV"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM4750Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM4750Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Atlas"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM4750Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-5000.txt" ]]; then
  echo "Skip mass 5000: missing ../datacards/bias-shapes-Mllg-5000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s5000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM5000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Envelope"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM5000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Dijet"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM5000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000VV"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM5000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Atlas"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s5000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM5000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Envelope"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM5000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Dijet"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM5000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000VV"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM5000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Atlas"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s5000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM5000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Envelope"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM5000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Dijet"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM5000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000VV"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM5000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Atlas"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5000Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-5500.txt" ]]; then
  echo "Skip mass 5500: missing ../datacards/bias-shapes-Mllg-5500.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s5500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM5500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Envelope"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM5500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Dijet"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM5500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500VV"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM5500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM5500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Atlas"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM5500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s5500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM5500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Envelope"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM5500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Dijet"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM5500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500VV"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM5500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM5500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Atlas"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM5500Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s5500: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM5500Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5500Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Envelope"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM5500Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5500Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Dijet"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM5500VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5500VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500VV"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM5500Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM5500Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Atlas"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM5500Atlas
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-6000.txt" ]]; then
  echo "Skip mass 6000: missing ../datacards/bias-shapes-Mllg-6000.txt"
else
  if [[ -f "../toys/higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_2s6000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet2sM6000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM6000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Envelope"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet2sM6000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM6000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Dijet"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet2sM6000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM6000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000VV"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000VV
  fi
  if [[ -s "fitDiagnostics18edijet2sM6000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet2sM6000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Atlas"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet2sM6000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_1s6000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet1sM6000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM6000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Envelope"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet1sM6000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM6000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Dijet"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet1sM6000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM6000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000VV"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000VV
  fi
  if [[ -s "fitDiagnostics18edijet1sM6000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet1sM6000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Atlas"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet1sM6000Atlas
  fi
  if [[ -f "../toys/higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.123456.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.123456.root"
  elif [[ -f "../toys/higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.root" ]]; then
    TOYS_FILE="../toys/higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.root"
  else
    echo "Skip toys for 18e_dijet_0s6000: missing GenerateOnly output"
    continue
  fi
  if [[ -s "fitDiagnostics18edijet0sM6000Envelope.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM6000Envelope.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Envelope"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,myIndex=-1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Envelope
  fi
  if [[ -s "fitDiagnostics18edijet0sM6000Dijet.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM6000Dijet.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Dijet"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Dijet
  fi
  if [[ -s "fitDiagnostics18edijet0sM6000VV.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM6000VV.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000VV"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=1 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000VV
  fi
  if [[ -s "fitDiagnostics18edijet0sM6000Atlas.root" ]]; then
    echo "Skipping existing fitDiagnostics: fitDiagnostics18edijet0sM6000Atlas.root"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Atlas"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M FitDiagnostics --setParameters r=0,pdf_index=2 --toysFile "${TOYS_FILE}" -t 100 --rMin 0 --rMax 10 --freezeParameters pdf_index --cminPreScan --cminPreFit 1 --robustFit 1 --cminDefaultMinimizerStrategy=0 --cminFallbackAlgo Minuit2,Simplex,0:0.1 --X-rtd MINIMIZER_freezeDisassociatedParams -n 18edijet0sM6000Atlas
  fi
fi
