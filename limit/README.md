# Final limit workflow

This directory contains the Run-2 excited lepton final-limit helper scripts.

## Environment

Use the Combine/ROOT environment for datacards and limits:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools/limit
```

Use the `llgm` Python environment for plotting:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
```

## Flow

1. Build per-year datacards:

```bash
./make_datacards_eeg_1718.sh \
  --out-dir cards/eeg \
  --min-mass 250 \
  --max-mass 6000 \
  --step 250
```

The script writes `y2017eeg_<mass>.txt` and `y2018eeg_<mass>.txt`.

2. Combine 2017 and 2018 datacards:

```bash
./make_combine_cards_1718.sh \
  --channel eeg \
  --input-dir cards/eeg \
  --output-dir combined/eeg
```

The script writes `combine_eeg_<mass>.txt`.

3. Run Combine asymptotic limits:

```bash
./run_combine_limits.sh \
  --channel eeg \
  --input-dir combined/eeg \
  --output-dir outputs/eeg
```

For a command preview without running Combine:

```bash
./run_combine_limits.sh \
  --channel eeg \
  --input-dir combined/eeg \
  --output-dir outputs/eeg \
  --dry-run
```

4. Draw final limit plots:

```bash
python draw_limits.py \
  --channels eeg \
  --input-dir-eeg outputs/eeg \
  --output plots/limit_plot.png \
  --include-theory
```

With both channels:

```bash
python draw_limits.py \
  --channels eeg,mmg \
  --input-dir-eeg outputs/eeg \
  --input-dir-mmg outputs/mmg \
  --output plots/limit_plot.png \
  --include-theory
```

## Theory Curves

`draw_limits.py --include-theory` draws hardcoded theory cross-section arrays
stored inside `draw_limits.py`; it does not read an external theory table.

The arrays were copied from the legacy script:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/draw_limits.py
```

That legacy script labels the source as `DrawLimits_noObs` macros. The original
macro/table, generator setup, PDF choice, LO/NLO status, and whether a k-factor
was already applied are not currently tracked in this repository.

Current interpretation:

- units are fb, matching the plot y-axis;
- `--theory-set 230621` is the default because it was the imported legacy
  workflow default;
- the curves should be treated as legacy reference curves until the original
  `DrawLimits_noObs` source or production note is recovered.

## Inputs

Defaults point to the old `CMSSW_10_6_27` production paths. Override them with
script options or environment variables:

```bash
LLGM_SIGEFF_2017E=/path/to/sigseleff2017e_pdfsyst.txt
LLGM_SIGEFF_2018E=/path/to/sigseleff2018e_pdfsyst.txt
LLGM_LIMIT_WS_2017E=/path/to/2017e/workspaces
LLGM_LIMIT_WS_2018E=/path/to/2018e/workspaces
LLGM_LIMIT_INPUT_DIR_EEG=/path/to/eeg/limit/roots
LLGM_LIMIT_INPUT_DIR_MMG=/path/to/mmg/limit/roots
```

`make_combine_cards_1718.sh --rewrite-workspaces` preserves the legacy
relative workspace path rewrite, but it is off by default because absolute
workspace paths are safer for the current workflow.
