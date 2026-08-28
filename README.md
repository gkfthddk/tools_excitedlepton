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

### Orthogonal-Dijet validation

The validated 2018 electron fixedMC production uses the final
`260710rangefix_final` signal fit, the
`dimensionless_rawmapped_fixed_endpoint_orthodijet` background basis, an
explicit toy seed, and Minuit strategy 0 for the fixed M2000 Dijet fit. New
setups must be generated in fresh directories; do not reuse old workspaces or
datacards after changing the basis or seeds.

Closure reports are built directly from canonical `fitDiagnostics*.root`
files. For the final 2018 electron 1000-toy production:

```bash
python summarize_bias_closure.py \
  --input dijet:18edijet:ws_18e_dj_o_p7p5_t1k_seed760018 \
  --input vv:18evv:ws_18e_vv_o_p7p5_t1k_seed760018 \
  --input atlas:18eatlas:ws_18e_at_o_p7p5_t1k_seed760018 \
  --expected-files 198 \
  --expected-toys 1000 \
  --output-dir bias_report_18e_p7p5_t1k_seed760018
```

The primary result is the inclusive median pull. The clean median, requiring
`fit_status >= 0 && fit_status % 100 == 0`, is a robustness check; bad-status
fractions must always be reported. Current closure checkpoints are:

| Year-channel combination | Toys | Max fixed inclusive | Max fixed clean | Criterion |
|---|---:|---:|---:|---|
| 2018e | 1000 | 0.384 | 0.384 | pass |
| 2017e | 1000 | 0.309 | 0.309 | pass |
| 2017m | 1000 | 0.351 | 0.351 | pass |
| 2018m | 1000 | 0.460 | 0.460 | pass |

The original 2018m 300-toy grid had two disclosed marginal excursions.
Independent 300-toy repeats passed, and the corresponding combined-600 medians
are at most 0.391 in absolute median pull. They remain historical checks. The
fresh deterministic per-job-seed 1000-toy production is now the final result:
all four year-channel combinations pass the complete output, seed-mapping,
inclusive/clean closure, and fit-status audits.

#### Orthogonal-Dijet pivot validation

The validated nominal pivot is 7.5 GeV. It is close to the covariance-derived
decorrelation estimate (median 7.75 GeV, interquartile range 6.88--8.24 GeV).
Paired 100-toy tests at 7.0, 7.5, 8.0, and 18.0 GeV found equivalent closure.
The independent 7.5 GeV 300-toy test passed, but its worst bootstrap interval
crossed the 0.5 criterion, so the decision was completed with a fresh
four-year-channel 1000-toy production. All four combinations pass; the global
worst inclusive median is -0.4603 and its bootstrap 95% interval
[-0.4853, -0.3570] does not reach -0.5.

`make_bias_setup.py` and `utils/workspace_builder.py` accept
`--orthogonal-dijet-pivot-gev`; omitting it now uses the validated 7.5 GeV
default. The historical paired screen can be reproduced with:

```bash
./prepare_orthogonal_dijet_pivot_scan.sh
```

This creates 12 fresh 100-toy setups (four pivots times three truth models)
using identical deterministic per-job seeds across pivots for matched A/B
comparisons. It validates the pivot written into every macro, job counts, and
toy/FitDiagnostics seed mapping, but does not submit the DAGs. Submit all 12 only
after an explicit decision with:

```bash
./submit_orthogonal_dijet_pivot_scan.sh --submit
```

After all DAGs finish, build the four closure reports and compact comparison
table with:

```bash
./summarize_orthogonal_dijet_pivot_scan.sh
```

The screen alone is not the decision evidence; use the completed independent
300-toy and four-year-channel 1000-toy results above.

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
  fit_muon_resolution_from_hist.C \
  fit_signal_variation_stable.C \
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
For the current AN260710 production, use the corrected v4 signal-shape table
and v4 signal workspaces, then create v5 copies with year/channel-decorrelated
background parameters. The high-level flow is:

1. `limit/decorrelate_background_workspaces.py`
2. `limit/make_datacards_eeg_1718.sh`
3. `limit/make_combine_cards_1718.sh --decorrelated-background`
4. `limit/run_combine_limits.sh --robust-minimizer`
5. `limit/draw_limits.py`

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

## Current Systematics State

The final nominal signal basis is `260710rangefix_final`. The corrected
`signal_shape_systematics_AN260710_v4.tsv` table contains 88 complete rows.
Scale variations are the signed relative shifts of the fitted signal mean in
the up/down samples with respect to the nominal fitted mean, and are used as
parametric shape nuisances. Resolution effects on the expected signal event
count are separate `lnN` assignments retained from AN Table 12.

Both v4 and background-decorrelated v5 workspace sets contain 22 ROOT files in
each of `2017e`, `2018e`, `2017m`, and `2018m`. The v5 per-year and combined
cards are also complete. The blind v5 expected-limit production is complete:
both `eeg` and `mmg` contain all 22 expected-limit ROOT files, all expected
quantiles are finite and ordered, and the checked logs contain no configured
fit-failure signature. Use v5 for the current 2017+2018 expected result. No
observed limits are included.

The repository does not yet contain the authoritative published 2016
statistical model, so the current result must not be labeled Full Run 2.
Recovered external legacy counting cards have been inventoried at the 12 common
mass points per channel through 5000 GeV, but remain unvalidated.
`limit/inventory_legacy_2016_cards.py`,
`limit/prepare_full_run2_combination.py`, and `limit/full_run2/` provide a
guarded provenance, SHA-256, mass-grid, shape-path, and nuisance-correlation
audit for reviewing and adding them. The tool prepares text
cards only; it does not silently run Combine or create a compositeness result.

The theory curves retain the existing published NLO k-factor because no
updated k-factor calculation is introduced in this analysis. Keep the original
publication or analysis-note citation with the AN and paper documentation.
