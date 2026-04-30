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
