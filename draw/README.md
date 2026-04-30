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

`run_all_draw.sh` sets `MPLCONFIGDIR` to `/tmp/matplotlib-$(id -u)` when it is
not already set, avoiding failures on systems where `$HOME/.config/matplotlib`
is not writable from batch or sandboxed jobs.
