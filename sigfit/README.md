# Signal fit plots for AN

ROOT/RooFit macros imported from `CMSSW_10_6_27/src/tools/sigfit`.

The AN-ready signal fit macro is:

```bash
root -l -b -q drawANsigFit_230407_CBGausConv_Mllg.C
```

The older per-channel fit macros and parameter plotting macro are kept for reproducibility:

```text
sigFit_230317_CBGausConv_Mllg*.C
sigfitparam_year.C
```

## Inputs

By default the macros read the old signal tree and selection-efficiency outputs:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output
/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output
```

Override them when running in a new production area:

```bash
LLGM_SIGNAL_TREE_DIR=/path/to/Analysis_SignalTree/output \
LLGM_SIGEFF_DIR=/path/to/Analysis_SigSelEffforAll/output \
LLGM_SIGFIT_OUTPUT_DIR=AN_sigfit_plots \
root -l -b -q drawANsigFit_230407_CBGausConv_Mllg.C
```

`LLGM_SIGFIT_OUTPUT_DIR` controls where plot directories are created. Fit-result `.txt` files are kept in this directory as imported reference outputs.

## Systematic variation fits

The stable EGM variation fitter covers both signal channels and years:

```bash
root -l -b -q \
  'fit_signal_variation_stable.C+("EGMboth","both","signal_variation_fit_results_stable","/path/to/Analysis_SignalTree/output","signal_variation_fit_plots_stable")'
```

The dedicated muon-resolution fitter reads the muon-systematic signal trees:

```bash
root -l -b -q \
  'fit_muon_resolution_from_hist.C+("both","muon_resolution_fit_results_stable","/path/to/Analysis_SignalTree_muonsyst/output","muon_resolution_fit_plots_stable")'
```

Both macros also provide a `*_one` entry point for focused mass-point checks.
Generated fit-result and plot directories are reproducible outputs and should
not be committed.
