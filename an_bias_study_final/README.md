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
- `workspace_builder.py` applies exact seed matches and linearly interpolates missing masses for `vv` and `atlas`.
- The checked current-code final dijet setup is in `workspaces_2018e_fixedmc_dijet_seedtable_final_setup`; it has seed-table values embedded in generated workspace macros.
- The repository has been trimmed to the final fixedMC workflow. Old 2017 runners, oldrates launchers, r-scan/debug-only macros, and one-off seed collection helpers were removed from the tracked code.

## Quantitative summary

See `tables/summary_metrics.csv`.

Largest absolute median pulls in the available final FitDiagnostics summaries:

- `dijet`: max `0.373` at 5500 GeV in the 2s injection, no point above `|0.5|`.
- `vv`: max `0.691` at 1000 GeV in the 2s injection; 14 fit/mass rows above `|0.5|`, none above `|1|`.
- `atlas`: max `0.589` at 1250 GeV in the 1s injection; 4 rows above `|0.5|`, none above `|1|`.

## AN conclusion

The seed-table fixedMC setup removes the large fit pathologies. The remaining effect is a modest mass-dependent drift, concentrated in non-dijet truth with positive signal injection and mostly in Dijet/Envelope fits. No available final summary has `|median pull| > 1`, so this residual drift is not large enough to change the AN-level bias conclusion. It should be described as a residual modeling/start-seed sensitivity rather than a blocking pathology.

One caveat: the existing `workspaces_2018e_fixedmc_dijet_signal` plots are stable, but that directory was generated before the current seed-table override was reflected in the dijet macro. Use `workspaces_2018e_fixedmc_dijet_seedtable_final_setup` as the reproducible final setup for any rerun.
