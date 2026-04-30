# LLGM Run-2 excited lepton tools

This repository contains helper tools for the CMS Run-2 excited lepton
(`llgamma`) analysis. Current work focuses on:

- validating the background-model bias study in this environment;
- adding signal and object systematics to datacards;
- producing final signal and limit plots.

## Repository Context

Current workspace:

```bash
/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

Legacy source used for imported plotting and limit scripts:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools
```

Do not remove or rewrite existing tracked analysis outputs unless explicitly
asked. Generated outputs should be ignored or written under existing ignored
directories such as `plots/`, `workspaces_*/`, `limit/outputs/`, or `/tmp`.

## Environments

### ROOT, RooFit, and Combine

Use this for ROOT macros, RooFit workspace checks, Combine datacards, and
limits:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools
```

Known verified ROOT version in this environment:

```text
ROOT 6.30.07
```

`combine` and `combineCards.py` are available after `cmsenv`.

### Python plotting

Use the `llgm` micromamba environment for `uproot`, `numpy`, `matplotlib`, and
`mplhep`:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

Observed package versions:

```text
uproot 5.6.9
numpy 2.4.0
matplotlib 3.10.8
mplhep 0.4.1
```

This Codex sandbox cannot write to `$HOME/.config/matplotlib`, so scripts set
or should use:

```bash
export MPLCONFIGDIR=/tmp/matplotlib-$(id -u)
mkdir -p "$MPLCONFIGDIR"
```

## Main Directories

- `draw/`: AN-style control/signal-region data/MC plots using Python.
- `sigfit/`: ROOT/RooFit signal fit macros and imported fit-result tables.
- `bkgMCfit/`: background MC/data fit-quality plots for function checks.
- `limit/`: final limit datacard, Combine, and limit plotting workflow.
- `utils/`: bias-study datacard and workspace generation helpers.
- `an_bias_study_final/`: curated bias-study plots and summary tables.

## Bias Study

Primary entry points:

```bash
python make_bias_setup.py --help
python utils/datacard_builder.py --help
python utils/workspace_builder.py --help
```

Existing final summaries live in:

```bash
an_bias_study_final/tables/
an_bias_study_final/median_pull/
an_bias_study_final/old_vs_new/
```

New `an_bias_study_final/fit_process/` files are ignored because they are
generated examples. Existing tracked examples remain tracked.

## Signal Fits

Signal-fit macros live in `sigfit/`. Compile/load validation:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools/sigfit

for m in \
  drawANsigFit_230407_CBGausConv_Mllg.C \
  sigFit_230317_CBGausConv_Mllg.C \
  sigFit_230317_CBGausConv_Mllg_17m.C \
  sigFit_230317_CBGausConv_Mllg_18e.C \
  sigFit_230317_CBGausConv_Mllg_18m.C \
  sigfitparam_year.C; do
  root -l -b -q -e "gROOT->LoadMacro(\"${m}++\");"
done
```

Input directories can be overridden with:

```bash
LLGM_SIGNAL_TREE_DIR=/path/to/Analysis_SignalTree/output
LLGM_SIGEFF_DIR=/path/to/Analysis_SigSelEffforAll/output
LLGM_SIGFIT_OUTPUT_DIR=/path/to/output
```

## Background Fit Checks

Background fit-quality macros live in `bkgMCfit/`. The imported legacy
directory contained many generated PNG files; this repo tracks only macros,
input lists, and a wrapper script. Outputs are ignored under `bkgMCfit/plots/`.

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools

bkgMCfit/run_bkg_fit.sh --mode mc --yearch 2017e --fitfn Dijet2
bkgMCfit/run_bkg_fit.sh --mode data --yearch 2017e --fitfn Dijet2
```

Useful presets:

```bash
bkgMCfit/run_bkg_fit.sh --preset mc-default
bkgMCfit/run_bkg_fit.sh --preset data-default
bkgMCfit/run_bkg_fit.sh --preset data-full
```

Input and output locations can be overridden with:

```bash
LLGM_BKGMCFIT_INPUT_DIR=/path/to/input_lists
LLGM_BKGMCFIT_OUTPUT_DIR=/path/to/plots
```

## Draw Plots

`draw/draw.py` reads ROOT histograms with `uproot`. Use the Python environment:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm

draw/run_all_draw.sh \
  --input-dir /path/to/Analysis_drawSR/output \
  --output-dir draw/plots
```

Relevant environment variables:

```bash
LLGM_DRAW_INPUT_DIR=/path/to/Analysis_drawSR/output
LLGM_DRAW_OUTPUT_DIR=draw/plots
```

## Final Limit Workflow

Final limit scripts live in `limit/`. See `limit/README.md` for details.
The high-level flow is:

1. `limit/make_datacards_eeg_1718.sh`
2. `limit/make_combine_cards_1718.sh`
3. `limit/run_combine_limits.sh`
4. `limit/draw_limits.py`

Example command preview:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools

limit/make_datacards_eeg_1718.sh \
  --out-dir limit/cards/eeg \
  --min-mass 250 \
  --max-mass 6000 \
  --step 250

limit/make_combine_cards_1718.sh \
  --channel eeg \
  --input-dir limit/cards/eeg \
  --output-dir limit/combined/eeg

limit/run_combine_limits.sh \
  --channel eeg \
  --input-dir limit/combined/eeg \
  --output-dir limit/outputs/eeg \
  --dry-run
```

Then plot with the Python environment:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm

python limit/draw_limits.py \
  --channels eeg \
  --input-dir-eeg limit/outputs/eeg \
  --output limit/plots/limit_plot.png \
  --include-theory
```

## Current Systematics Goal

Systematics to implement in datacards:

- electron/photon energy scale and resolution;
- muon momentum scale and resolution;
- signal mean mass uncertainty, added in quadrature;
- all represented as log-normal (`lnN`) uncertainties.

Prefer extending existing datacard scripts rather than rewriting the workflow.
Ask for missing file paths for variation inputs, final Combine outputs, or
k-factor tables when needed.
