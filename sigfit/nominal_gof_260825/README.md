# Nominal signal goodness-of-fit

This diagnostic tests the exact `260710rangefix_final` one-sided Crystal Ball
convolved with a Gaussian against the recovered positive-weight signal MC. It
does not modify the current nominal fit, signal workspaces, or limit inputs.

The unbinned production model is evaluated with the algebraically identical
log-stable implementation in `limit/plot_legacy_final_signal_shapes.py`.
Twenty equal-probability bins are defined from the frozen nominal PDF inside
the recorded fit range and are used only for the GOF diagnostic.

Two results are reported:

- `frozen`: the stored nominal parameters are held fixed;
- `family_refit`: the same five-parameter CB-convolved-Gaussian family is
  refitted with a weighted binned likelihood in the fixed GOF bins.

The primary statistic is the Bohm-Zech effective-count likelihood-ratio
deviance against the saturated model. A high-side cumulative residual above
the nominal 80th percentile is recorded as a secondary tail-sensitive
statistic. Zero-weight events are discarded. Toy datasets retain the observed
positive event weights, randomly permute them, and draw new masses from the
relevant fitted PDF. Every family toy is refitted before its statistics are
evaluated.

Converged toy fits that reach a parameter boundary remain in the calibrated
GOF distribution and are reported through a separate boundary fraction.
Removing them would condition the p-value on a favorable fit outcome. Actual
optimizer failures are counted separately.

The fixed-parameter and family-refit p-values answer different questions and
must both be reported. This construction assumes that the pileup weight is an
external importance weight under the signal-shape null. It must not be used if
negative weights are present.

Run the five predeclared points with:

```bash
./sigfit/nominal_gof_260825/run_focused_nominal_gof.sh focused_t200 200
```

Use a fresh tag for every run. `runs/<tag>/summary.tsv` is the compact result;
per-point JSON, toy TSV, PNG, and PDF files retain the audit details.
