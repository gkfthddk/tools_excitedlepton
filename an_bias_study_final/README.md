# 2018e fixedMC bias-study AN package

This directory collects the bias-study material intended for AN review.

## Final plot set

- `median_pull/`: final median-pull plots for 2018e fixedMC truth models `dijet`, `vv`, and `atlas`, with 0/1/2 signal injection.
- `fit_process/`: representative postfit / fit-process debug plots for the remaining drift cases.
- `old_vs_new/`: old 230616-style 2018e dijet median-pull plots next to the final fixedMC/seed-table candidate plots.
- `tables/`: CSV summaries extracted from the final FitDiagnostics ROOT files.

## Setup status

- Seed table: `seed_tables/2018e_dimensionless_background_seeds.tsv`.
- Current code path: `make_bias_setup.py` reads the default seed table and passes it into `utils/workspace_builder.py`.
- `workspace_builder.py` applies exact seed matches and linearly interpolates missing masses for seeded background models.
- Generated `workspaces_*` setup directories are reproducible outputs and are intentionally not tracked.
- The repository has been trimmed to the final fixedMC workflow. Old 2017 runners, oldrates launchers, r-scan/debug-only macros, and one-off seed collection helpers were removed from the tracked code.

## Runtime environment

- Python automation, including `make_bias_setup.py` and scripts under `utils/`, should be run in the `mamba` environment named `llgm`.
- Scripts/macros that call ROOT directly, including `*.C`, `make_workspaces.sh`, `run_toys.sh`, `run_fitdiag.sh`, `make_pull_hists.sh`, `plot_median_pull.sh`, and seed refit scripts, require the CMSSW runtime environment from `cmsenv`.
- Typical setup:

```bash
mamba activate llgm
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools
```

## `make_bias_setup.py` manual

`make_bias_setup.py` is the one-shot setup generator for this repo. It does not run the full bias
study by itself. Instead, it creates the workspace macros, datacards, local runner scripts, condor
submit files, and the postprocessing scripts needed to reproduce the old bias-study workflow.

Use the `llgm` mamba environment for this Python step:

```bash
mamba activate llgm
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

Recommended final 2018e fixedMC setup command:

```bash
python3 make_bias_setup.py \
  --year 2018 \
  --channel e \
  --workspace-mode fixedmc \
  --fixedmc-truth-model dijet \
  --fixedmc-debug-multipdf \
  --fixedmc-use-old-230614-settings \
  --safe-background-functions \
  --dimensionless-dijet \
  --out-dir workspaces_2018e_fixedmc_dijet_seedtable_final_setup \
  --workspace-dir-prefix ../ \
  --num-toys 100
```

To generate parallel final setups for all three truth models, change only `--fixedmc-truth-model`
and `--out-dir`, for example `dijet`, `vv`, and `atlas`.

Key options:

- `--year 2018 --channel e`: selects the 2018 electron channel defaults.
- `--workspace-mode fixedmc`: builds pseudo-data workspaces from an internal background generator.
- `--fixedmc-truth-model {dijet,vv,atlas}`: chooses the truth model used to generate pseudo-data.
- `--fixedmc-debug-multipdf`: keeps a RooMultiPdf in the workspace and writes truth-specific toy and fit jobs.
- `--fixedmc-debug-models dijet,vv,atlas`: optional explicit list of fit models. If omitted, all three are used.
- `--fixedmc-use-old-230614-settings`: matches the old 2018e bias-study signal-rate and fit-range conventions. It sets the fixedMC yield to 659 and uses the nominal `sigseleff` signal rates.
- `--safe-background-functions`: uses scaled safe forms for `vv` and `atlas`; this is the default and should be kept.
- `--dimensionless-dijet`: uses `mllg/13000` in the Dijet formula. This is part of the final stabilized setup.
- `--background-seed-file`: optional explicit seed table. If omitted, the default path is `seed_tables/2018e_dimensionless_background_seeds.tsv`.
- `--num-toys 100`: number of toys for both `GenerateOnly` and `FitDiagnostics`.
- `--min-mass`, `--max-mass`, `--step`: mass grid controls. The script also includes the extra high masses 5500 and 6000.
- `--out-dir`: output setup directory. Use a new directory for each truth model or test variant.

Generated files in `--out-dir`:

- `scripts/makeRooMultiPdfWorkspace_*.C`: per-mass ROOT workspace macros.
- `datacards/bias-shapes-Mllg-*.txt`: Combine datacards.
- `make_workspaces.sh`, `workspace.sub`: workspace production.
- `run_toys.sh`, `toy.sub`: toy generation.
- `run_fitdiag.sh`, `fitdiag.sub`: FitDiagnostics jobs.
- `make_pull_hists.sh`: creates the pull ROOT files through `drawR.C`.
- `plot_median_pull.sh`: creates median-pull PNG plots through `medianpull_forEXONH.C`.
- `workflow.dag`: condor DAG tying workspace, toy, fit, and postprocessing steps together.
- `run_mass4000_test.sh`: small local diagnostic runner for the 4000 GeV point.

After setup generation, switch to the CMSSW runtime environment before running ROOT or Combine:

```bash
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools/workspaces_2018e_fixedmc_dijet_seedtable_final_setup
```

Local execution sequence:

```bash
bash make_workspaces.sh
bash run_toys.sh
bash run_fitdiag.sh
bash make_pull_hists.sh
bash plot_median_pull.sh
```

Condor execution sequence:

```bash
condor_submit workspace.sub
condor_submit toy.sub
condor_submit fitdiag.sub
bash make_pull_hists.sh
bash plot_median_pull.sh
```

or submit the generated DAG if the site configuration supports it:

```bash
condor_submit_dag workflow.dag
```

Sanity checks after setup generation:

- Inspect one generated macro and confirm `dijet2` uses `mllg/13000` when `--dimensionless-dijet` is set.
- Confirm `vv_0/vv_1/vv_2` and `atlas_0/atlas_1/atlas_2` values come from the seed table for the requested mass.
- Confirm `toy_jobs.txt` and `fitdiag_jobs.txt` contain the intended truth model, fit models, and 0/1/2 signal injections.
- Confirm ROOT/Combine steps are not run from only the `llgm` mamba environment; they need `cmsenv`.

Avoid for final production unless intentionally doing a legacy comparison:

- `--raw-dijet`: old raw Dijet formula.
- `--unsafe-background-functions`: old unscaled `vv`/`atlas` expressions.
- `--fixedmc-debug-simple`: one-PDF debug mode, not the final RooMultiPdf workflow.
- `--fixedmc-baseline`: Dijet-only sanity check, not the final AN setup.

## Reproduction and analysis workflow

The old reference workflow is
`CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/230616_BiasStudy_10data_1syst`.
It organized the bias study by hand into per-year and per-truth-model directories:
workspace macros from `MakeWorkspaces*.sh`, datacards named `bias-shapes-Mllg-<mass>.txt`,
toy generation through `exegen*.sh`, FitDiagnostics through `exews.sh` or condor wrappers,
pull histograms through `drawR.C`, input lists through `makelist.sh`, and final median-pull
plots through `medianpull_forEXONH.C`.

This repo keeps the same physics sequence but makes it reproducible from a single setup command.
The intended staged workflow is:

1. Confirm the seed table used for fixedMC start values:
   `seed_tables/2018e_dimensionless_background_seeds.tsv`.
   The table should be checked for mass coverage, abrupt mass-dependent jumps, and parameter values
   sitting near fit bounds. If the table is inadequate, rerun the seed refit scripts before producing
   final plots.

2. Generate the fixedMC setup with `make_bias_setup.py`.
   This replaces the old `MakeWorkspaces*.sh`, copied datacards, `exegen*.sh`, `exews.sh`,
   `drawrexe.sh`, `drawexe.sh`, and `makelist.sh` bookkeeping.
   The reproducible setup directory, such as `workspaces_2018e_fixedmc_dijet_seedtable_final_setup`,
   should be regenerated locally from the command above rather than committed.

3. Build workspaces.
   Run `make_workspaces.sh` locally or submit `workspace.sub`.
   The generated workspace macros in `scripts/` should show the dimensionless Dijet formula and
   seed-table `vv`/`atlas` start values. This is the direct replacement for old
   `makeRooMultiPdfWorkspace_*.C` production.

4. Generate toys and run fits.
   Run `run_toys.sh` and `run_fitdiag.sh`, or submit the generated condor/DAG files.
   This reproduces the old bias grid over masses, truth model, fit model, and 0/1/2 signal injection.
   The expected fit outputs are `fitdiag/higgsCombine*.FitDiagnostics*.root`.

5. Produce pull histograms and median-pull plots.
   Run `make_pull_hists.sh` followed by `plot_median_pull.sh`.
   These are the current wrappers around `drawR.C` and `medianpull_forEXONH.C`, matching the old
   draw/list/median-pull plotting step.

6. Summarize FitDiagnostics numerically.
   Use `summarize_fitdiag_params.C` to extract `median_r`, `median_pull`, fit status, and selected
   postfit parameters into CSV. The AN-ready summaries are stored in `tables/`, with the compact
   decision table in `tables/summary_metrics.csv`.

7. Inspect residual pathologies.
   Use `plot_fit_process.C` for representative toys where the median-pull plots show visible drift.
   The AN package keeps only selected examples in `fit_process/`, not every debug plot.

8. Compare old and new only where it supports the AN conclusion.
   The `old_vs_new/` directory keeps the old 230616-style dijet median-pull plots next to the current
   fixedMC/seed-table candidate plots. Other historical trial directories are intentionally excluded
   from the tracked repo.

9. Decide the AN statement.
   The criterion used here is the size and pattern of `median_pull` versus mass and injection.
   Large failures or `|median pull| > 1` would require another seed/table or fit-stability iteration.
   The current summaries show only residual mass-dependent drift, so the setup is adequate for the
   AN conclusion.

## Quantitative summary

See `tables/summary_metrics.csv`.

Largest absolute median pulls in the previously available FitDiagnostics summaries:

- `dijet`: max `0.373` at 5500 GeV in the 2s injection, no point above `|0.5|`.
- `vv`: max `0.691` at 1000 GeV in the 2s injection; 14 fit/mass rows above `|0.5|`, none above `|1|`.
- `atlas`: max `0.589` at 1250 GeV in the 1s injection; 4 rows above `|0.5|`, none above `|1|`.

## AN conclusion

The previous seed-table fixedMC setup removed most large fit pathologies, but the atlas-truth 0s 2000 GeV check exposed a Dijet/Envelope failure with `|median pull| > 1`. The current working hypothesis is a bad dimensionless Dijet initialization, not a signal-fit issue. The AN-level conclusion should be finalized only after regenerating the atlas setup with the corrected Dijet seed and rerunning the affected median-pull summaries.

One caveat: the existing `workspaces_2018e_fixedmc_dijet_signal` plots are stable, but that directory was generated before the current seed-table override was reflected in the dijet macro. Regenerate `workspaces_2018e_fixedmc_dijet_seedtable_final_setup` from `make_bias_setup.py` for any rerun.
