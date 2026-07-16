# AN 260710 signal-fit final set

This directory contains the confirmed 260710 range-fixed signal-fit outputs for
the AN.

## Use for AN

- `fit_results/AN_260710rangefix_finalmllg*fitResult.txt`
- `parameter_plots/AN_260710rangefix_final_SigFitPar*.{png,pdf}`
- `multipanel_plots/AN_fig13_like_signal_fit_*.png`
- `multipanel_plots/AN_fig14_like_signal_fit_parameters_*.png`
- `checks/AN_260710rangefix_final_sigfit_parameter_check.png`

## Provenance

The final source tag is `260710rangefix_final`.

The generation scripts used for the final set are preserved in `scripts/`.
Original unprefixed outputs are preserved under `source_outputs/`.

Intermediate range-scan and stabilization outputs were moved out of the sigfit
top level into:

- `../archive_260710_range_scan/`
- `../archive_260710_intermediate/`
