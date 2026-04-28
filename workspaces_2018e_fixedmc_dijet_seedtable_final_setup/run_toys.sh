#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CARDS_DIR="${SCRIPT_DIR}/datacards"
TOYS_DIR="${SCRIPT_DIR}/toys"
mkdir -p "${TOYS_DIR}"
cd "${TOYS_DIR}"

if [[ ! -f "../datacards/bias-shapes-Mllg-250.txt" ]]; then
  echo "Skip mass 250: missing ../datacards/bias-shapes-Mllg-250.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s250"
    combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s250
  fi
  if [[ -s "higgsCombine18e_dijet_1s250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s250"
    combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s250
  fi
  if [[ -s "higgsCombine18e_dijet_0s250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s250"
    combine ../datacards/bias-shapes-Mllg-250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s250
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-500.txt" ]]; then
  echo "Skip mass 500: missing ../datacards/bias-shapes-Mllg-500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s500"
    combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s500
  fi
  if [[ -s "higgsCombine18e_dijet_1s500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s500"
    combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s500
  fi
  if [[ -s "higgsCombine18e_dijet_0s500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s500"
    combine ../datacards/bias-shapes-Mllg-500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-750.txt" ]]; then
  echo "Skip mass 750: missing ../datacards/bias-shapes-Mllg-750.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s750"
    combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s750
  fi
  if [[ -s "higgsCombine18e_dijet_1s750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s750"
    combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s750
  fi
  if [[ -s "higgsCombine18e_dijet_0s750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s750"
    combine ../datacards/bias-shapes-Mllg-750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s750
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1000.txt" ]]; then
  echo "Skip mass 1000: missing ../datacards/bias-shapes-Mllg-1000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s1000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s1000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1000"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1000
  fi
  if [[ -s "higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s1000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s1000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1000"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1000
  fi
  if [[ -s "higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s1000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s1000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1000"
    combine ../datacards/bias-shapes-Mllg-1000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1000
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1250.txt" ]]; then
  echo "Skip mass 1250: missing ../datacards/bias-shapes-Mllg-1250.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s1250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s1250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1250"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1250
  fi
  if [[ -s "higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s1250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s1250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1250"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1250
  fi
  if [[ -s "higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s1250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s1250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1250"
    combine ../datacards/bias-shapes-Mllg-1250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1250
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1500.txt" ]]; then
  echo "Skip mass 1500: missing ../datacards/bias-shapes-Mllg-1500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s1500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s1500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1500"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1500
  fi
  if [[ -s "higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s1500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s1500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1500"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1500
  fi
  if [[ -s "higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s1500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s1500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1500"
    combine ../datacards/bias-shapes-Mllg-1500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-1750.txt" ]]; then
  echo "Skip mass 1750: missing ../datacards/bias-shapes-Mllg-1750.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s1750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s1750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1750"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s1750
  fi
  if [[ -s "higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s1750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s1750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1750"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s1750
  fi
  if [[ -s "higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s1750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s1750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1750"
    combine ../datacards/bias-shapes-Mllg-1750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s1750
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2000.txt" ]]; then
  echo "Skip mass 2000: missing ../datacards/bias-shapes-Mllg-2000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s2000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s2000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2000"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2000
  fi
  if [[ -s "higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s2000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s2000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2000"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2000
  fi
  if [[ -s "higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s2000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s2000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2000"
    combine ../datacards/bias-shapes-Mllg-2000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2000
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2250.txt" ]]; then
  echo "Skip mass 2250: missing ../datacards/bias-shapes-Mllg-2250.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s2250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s2250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2250"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2250
  fi
  if [[ -s "higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s2250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s2250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2250"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2250
  fi
  if [[ -s "higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s2250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s2250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2250"
    combine ../datacards/bias-shapes-Mllg-2250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2250
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2500.txt" ]]; then
  echo "Skip mass 2500: missing ../datacards/bias-shapes-Mllg-2500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s2500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s2500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2500"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2500
  fi
  if [[ -s "higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s2500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s2500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2500"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2500
  fi
  if [[ -s "higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s2500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s2500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2500"
    combine ../datacards/bias-shapes-Mllg-2500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-2750.txt" ]]; then
  echo "Skip mass 2750: missing ../datacards/bias-shapes-Mllg-2750.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s2750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s2750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2750"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s2750
  fi
  if [[ -s "higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s2750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s2750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2750"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s2750
  fi
  if [[ -s "higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s2750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s2750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2750"
    combine ../datacards/bias-shapes-Mllg-2750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s2750
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3000.txt" ]]; then
  echo "Skip mass 3000: missing ../datacards/bias-shapes-Mllg-3000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s3000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s3000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3000"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3000
  fi
  if [[ -s "higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s3000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s3000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3000"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3000
  fi
  if [[ -s "higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s3000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s3000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3000"
    combine ../datacards/bias-shapes-Mllg-3000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3000
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3250.txt" ]]; then
  echo "Skip mass 3250: missing ../datacards/bias-shapes-Mllg-3250.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s3250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s3250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3250"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3250
  fi
  if [[ -s "higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s3250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s3250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3250"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3250
  fi
  if [[ -s "higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s3250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s3250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3250"
    combine ../datacards/bias-shapes-Mllg-3250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3250
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3500.txt" ]]; then
  echo "Skip mass 3500: missing ../datacards/bias-shapes-Mllg-3500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s3500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s3500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3500"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3500
  fi
  if [[ -s "higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s3500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s3500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3500"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3500
  fi
  if [[ -s "higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s3500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s3500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3500"
    combine ../datacards/bias-shapes-Mllg-3500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-3750.txt" ]]; then
  echo "Skip mass 3750: missing ../datacards/bias-shapes-Mllg-3750.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s3750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s3750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3750"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s3750
  fi
  if [[ -s "higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s3750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s3750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3750"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s3750
  fi
  if [[ -s "higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s3750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s3750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3750"
    combine ../datacards/bias-shapes-Mllg-3750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s3750
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4000.txt" ]]; then
  echo "Skip mass 4000: missing ../datacards/bias-shapes-Mllg-4000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s4000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s4000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4000"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4000
  fi
  if [[ -s "higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s4000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s4000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4000"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4000
  fi
  if [[ -s "higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s4000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s4000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4000"
    combine ../datacards/bias-shapes-Mllg-4000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4000
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4250.txt" ]]; then
  echo "Skip mass 4250: missing ../datacards/bias-shapes-Mllg-4250.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s4250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s4250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4250"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4250
  fi
  if [[ -s "higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s4250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s4250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4250"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4250
  fi
  if [[ -s "higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s4250.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s4250"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4250"
    combine ../datacards/bias-shapes-Mllg-4250.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4250
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4500.txt" ]]; then
  echo "Skip mass 4500: missing ../datacards/bias-shapes-Mllg-4500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s4500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s4500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4500"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4500
  fi
  if [[ -s "higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s4500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s4500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4500"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4500
  fi
  if [[ -s "higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s4500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s4500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4500"
    combine ../datacards/bias-shapes-Mllg-4500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-4750.txt" ]]; then
  echo "Skip mass 4750: missing ../datacards/bias-shapes-Mllg-4750.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s4750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s4750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4750"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s4750
  fi
  if [[ -s "higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s4750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s4750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4750"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s4750
  fi
  if [[ -s "higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s4750.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s4750"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4750"
    combine ../datacards/bias-shapes-Mllg-4750.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s4750
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-5000.txt" ]]; then
  echo "Skip mass 5000: missing ../datacards/bias-shapes-Mllg-5000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s5000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s5000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s5000"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s5000
  fi
  if [[ -s "higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s5000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s5000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s5000"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s5000
  fi
  if [[ -s "higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s5000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s5000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s5000"
    combine ../datacards/bias-shapes-Mllg-5000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s5000
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-5500.txt" ]]; then
  echo "Skip mass 5500: missing ../datacards/bias-shapes-Mllg-5500.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s5500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s5500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s5500"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s5500
  fi
  if [[ -s "higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s5500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s5500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s5500"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s5500
  fi
  if [[ -s "higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s5500.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s5500"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s5500"
    combine ../datacards/bias-shapes-Mllg-5500.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s5500
  fi
fi

if [[ ! -f "../datacards/bias-shapes-Mllg-6000.txt" ]]; then
  echo "Skip mass 6000: missing ../datacards/bias-shapes-Mllg-6000.txt"
else
  if [[ -s "higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_2s6000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_2s6000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s6000"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 2 --saveToys -n 18e_dijet_2s6000
  fi
  if [[ -s "higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_1s6000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_1s6000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s6000"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 1 --saveToys -n 18e_dijet_1s6000
  fi
  if [[ -s "higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.123456.root" || -s "higgsCombine18e_dijet_0s6000.GenerateOnly.mH120.root" ]]; then
    echo "Skipping existing toys: 18e_dijet_0s6000"
  else
    echo "Running: combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s6000"
    combine ../datacards/bias-shapes-Mllg-6000.txt -M GenerateOnly --setParameters pdf_index=0 --freezeParameters pdf_index --toysFrequentist -t 100 --expectSignal 0 --saveToys -n 18e_dijet_0s6000
  fi
fi
