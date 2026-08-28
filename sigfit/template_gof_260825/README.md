# Adaptive signal-template cross-validation

This is a focused model-adequacy screen for a weighted adaptive histogram
signal template. It does not create a production workspace or replace
`260710rangefix_final`.

For each predeclared point, events with positive `Wpu` are deterministically
split into five folds. Four folds define weighted-quantile template bins and
their probabilities. The held-out fold is evaluated with the Bohm-Zech
effective-count saturated deviance and a high-side cumulative-residual
statistic. The frozen nominal CB-convolved-Gaussian PDF is evaluated in the
same validation bins. Metrics are summed only over held-out folds.

The number of template bins is fixed by the full-sample effective event count:

```text
N_bins = clamp(floor(N_eff / 150), 12, 30)
```

This keeps approximately 150 effective events per bin before the split. The
screen tests whether a template generalizes better than the frozen analytic
PDF; it is not a formal final GOF p-value. A passing result is required before
building or validating an actual `RooHistPdf` workspace.

Run the five focused points with:

```bash
./sigfit/template_gof_260825/run_focused_template_cv.sh focused_v1
```

Results are written to `runs/<tag>/summary.tsv`, with per-point fold tables and
comparison plots in the same directory.

## Actual RooHistPdf compatibility check

After the cross-validation screen, build candidate-only workspaces for the
focused 2018 electron 250 and 1000 GeV points with:

```bash
./sigfit/template_gof_260825/run_roohistpdf_compatibility.sh focused_v1
```

The builder creates a weighted adaptive `RooDataHist`, imports a zero-order
`RooHistPdf` named `signal`, and copies the validated v5 data, background
`RooMultiPdf`, normalization, and PDF index into a new workspace. It then
reopens the file and checks normalization, finite positive bin-center
evaluation, and toy generation. It also writes a single-year diagnostic
datacard that points to the candidate workspace.

This is a technical compatibility check, not a production signal model. The
histogram PDF does not currently depend on the Gaussian-constrained signal
mean-scale nuisance. A candidate cannot replace the final model until a
template morphing prescription implements and validates that dependency.

The focused 2018 electron A/B check on 2026-08-25 passed RooFit serialization,
unit normalization, finite evaluation, 2,000-event generation, and
`text2workspace.py` conversion at 250 and 1000 GeV. It did not pass the final
Combine inference check. With the same v5 background and nuisance setup, the
analytic-signal controls recovered Asimov central values of 0.99997 and
1.00000. The histogram candidate returned 4.797 at 250 GeV and failed at
1000 GeV. `RooHistPdf` generation stores the adaptive template as 30 or 28
weighted support entries, respectively; this binned support did not profile
reliably with the unbinned analytic background. The zero-order histogram
candidate is therefore rejected for the current unbinned model.
