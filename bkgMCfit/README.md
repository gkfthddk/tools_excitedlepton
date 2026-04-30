# bkgMCfit

Background fit validation macros imported from the old CMSSW area:

`/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/bkgMCfit`

Only source macros, execution wrapper, and input file lists are tracked here.
Generated PNG/PDF/ROOT outputs are ignored and should be written under `plots/`.

## Environment

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

## Inputs

Input list files live in `bkgMCfit/input_lists/`.

- `list_17e3`, `list_17m3`, `list_18e3`, `list_18m3`: weighted background MC lists used by `fit_bkgmc_unbin_likelihood_forEXONH_fitquality_param.C`.
- `data10_17e`, `data10_17m`, `data10_18e`, `data10_18m`: reduced data lists used by `fit_bkgmc_unbin_likelihood_forEXONH_fitquality_forData.C`.
- `list_2017edata`, `list_2017mdata`, `list_2018edata`, `list_2018mdata`: full data lists kept for reference.

Override the list location if needed:

```bash
export LLGM_BKGMCFIT_INPUT_DIR=/path/to/input_lists
```

## Running

Single MC fit:

```bash
bkgMCfit/run_bkg_fit.sh --mode mc --yearch 2017e --fitfn Dijet2
```

Single data fit:

```bash
bkgMCfit/run_bkg_fit.sh --mode data --yearch 2017e --fitfn Dijet2
```

Presets equivalent to the old focused scripts:

```bash
bkgMCfit/run_bkg_fit.sh --preset mc-default
bkgMCfit/run_bkg_fit.sh --preset data-default
```

Full data scan equivalent to the old `exedata10.sh` flow:

```bash
bkgMCfit/run_bkg_fit.sh --preset data-full
```

Output directory defaults to `bkgMCfit/plots/` and can be overridden:

```bash
export LLGM_BKGMCFIT_OUTPUT_DIR=/tmp/bkgMCfit_plots
```

## Notes

The imported macros still preserve the original fit-function definitions and parameter ranges. Cleanup done during import is limited to:

- separate tracked inputs from generated plots;
- make input and output paths independent of the current working directory;
- add missing includes for ROOT 6 ACLiC;
- avoid RooPlot object-index lookup for pull plots by naming the fit curve;
- fail early when an input list is missing or loads no events.
