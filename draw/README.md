# AN draw plots

Python plotting code imported from `CMSSW_10_6_27/src/tools/draw`.

## Inputs

The default input directory is the old production output:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_drawSR/output
```

Override it with either an option or an environment variable:

```bash
./run_all_draw.sh --input-dir /path/to/Analysis_drawSR/output --output-dir plots

./run_all_draw.sh --input-dir /path/to/Analysis_drawSR/output --output-dir plots --make-panels

LLGM_DRAW_INPUT_DIR=/path/to/Analysis_drawSR/output \
LLGM_DRAW_OUTPUT_DIR=plots \
./run_all_draw.sh
```

The input files are expected to follow:

```text
tuneP_<year><region>_<sample>_<channel>.root
```

## Dependencies

`draw.py` uses `uproot`, `numpy`, `matplotlib`, and `mplhep`.
`make_kinematic_panels.py` and `make_mass_panels.py` use `Pillow`.

`run_all_draw.sh` sets `MPLCONFIGDIR` to `/tmp/matplotlib-$(id -u)` when it is
not already set, avoiding failures on systems where `$HOME/.config/matplotlib`
is not writable from batch or sandboxed jobs.

## 3x3 kinematic panels

For AN Figures 63-70, build 3x3 panels after the per-variable plots exist:

```bash
python make_kinematic_panels.py --plot-dir plots
```

Each panel is written next to the source plots:

```text
plots/<CR|SR>/<year>_<Estar|Mustar>/kinematics_3x3.png
```

Rows are `pT`, `eta`, and `phi`. Columns are leading lepton, trailing lepton,
and photon.

## 2x2 mass panels

For AN Figures 71-73, build 2x2 mass panels after the per-variable plots exist:

```bash
python make_mass_panels.py --plot-dir plots
```

The outputs are:

```text
plots/panels/figure71_mll_cr_2x2.png
plots/panels/figure72_mll_sr_2x2.png
plots/panels/figure73_mllg_cr_2x2.png
```

Rows are 2017 and 2018. Columns are `Estar` and `Mustar`.
