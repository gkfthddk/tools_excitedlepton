# Signal-fit legacy-seed multi-start diagnostic

This directory tests whether the current signal fit and the legacy parameter
point converge to the same minimum when used as seeds for the same likelihood
fit. It does not add a new signal function and does not modify the canonical
`AN_260710rangefix_final` results.

## Fixed fit definition

- Function: a one-sided Crystal Ball shape convolved with a Gaussian.
- Evaluation: the same one-sided Crystal Ball formula is evaluated in the log
  domain before convolution. This avoids the `(n/alpha)^n` overflow seen in
  `RooCBShape` near the nominal `n~100`, small-`|alpha|` parameter region; it
  does not introduce a different shape family.
- Input: current recovered weighted signal tree (`Wpu`).
- Fit range: the current final `AN_260710rangefix_final` range.
- Bounds: the current stable-fit bounds.
- Floating parameters: `n`, `mean`, `sigma`, `alpha`, and `Gsigma`.
- Fixed parameter: Gaussian mean at zero.
- Minimization: weighted unbinned RooFit likelihood, strategy 2, Hesse,
  `SumW2Error(true)`, no Minos.
- FFT evaluation: 8192 cache bins and buffer fraction 0.25 for fresh runs made
  after the full-grid v1 diagnostic. The earlier `fixedtail_full_v1` inherited
  RooFit's 100-bin default and must not be promoted as a precision fit.
- The only difference between attempts is the initial parameter seed.

## Focused points

The first run covers the five points where the legacy shape was preferred in
the peak/high-shoulder diagnostic:

```text
2017e M250
2018e M250
2018m M250
2017m M500
2018e M1000
```

## Run

This is a multi-minute local ROOT job. Run it directly:

```bash
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
./sigfit/multistart_legacyseed_260824/run_focused_multistart.sh focused_v1
```

Use a new run tag for every retry. Existing run directories are never
overwritten.

## Outputs

Results are written under `runs/<run-tag>/`:

```text
attempts/              per-seed ROOT result, TSV, PNG, and PDF
logs/                  complete ROOT logs
attempts_combined.tsv  all ten attempts
comparison.tsv         final-seed versus legacy-seed minNLL
selected.tsv           lowest valid minNLL attempt per point
summary.txt            terminal summary
```

A valid attempt requires `status=0`, `covQual=3`, finite EDM/minNLL, and no
floating parameter at a configured bound. The lowest valid minNLL is selected.
If neither seed is strictly valid but at least one fit converged, the summary
is still written with `selection_status=no_strict_valid`; that row is a
diagnostic lowest-NLL attempt and must not replace a canonical fit result.
The `abs(delta minNLL) < 0.1` field is only a numerical same-basin diagnostic;
it is not a likelihood-ratio significance threshold for weighted MC.

If both seeds converge to the same minimum, retain the current fit strategy.
If a legacy-seeded attempt reaches a lower valid minimum, add a few jittered
starts around that solution before changing any canonical fit result. If the
same minNLL is reached with materially different parameter values, treat the
fit as non-identifiable and inspect the profile/covariance before choosing a
solution.

## Fixed-tail A/B after the floating-tail diagnostic

If the log-stable floating-tail fit drives `n` and `alpha` to their bounds, run
the constrained A/B:

```bash
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
./sigfit/multistart_legacyseed_260824/run_focused_fixedtail.sh fixedtail_v1
```

For both candidates, `mean`, `sigma`, and `Gsigma` start from the same final
seed and float. The candidate-specific `n` and `alpha` values are fixed to the
current final or legacy table values. This isolates the tail-shape hypothesis
without introducing another function family. In addition to the NLL summary,
the runner writes `region_comparison.tsv` and `region_summary.txt` for the
mode-to-q84 shoulder and high-side pull comparison.

## Focused DSCB model-adequacy screen

The fixed-tail A/B compares two tail prescriptions but does not establish
absolute goodness of fit. Run the exploratory asymmetric double-sided Crystal
Ball screen against the unchanged `fixedtail_v1` final-tail baseline with:

```bash
./sigfit/multistart_legacyseed_260824/run_focused_dscb.sh dscb_v1
```

The DSCB screen uses the same weighted signal tree and final fit range. It
floats only `mean`, `sigmaL`, and `sigmaR`. Two predeclared fixed-tail
hypotheses are tested: `(alphaL, alphaR) = (2, 1)` and `(1, 0.5)`, both with
`nL = nR = 10`. The all-floating and fixed-exponent smoke tests produced a
singular `SumW2` covariance, directly showing that point-by-point DSCB tails
are not identifiable. The constrained screen tests whether the family can
remove the coherent residual structure with the same number of floating
parameters as the fixed-tail baseline; it is not a nominal prescription. A
nominal DSCB would require pooled/shared tail determination followed by
fixed-tail refits and an independently calibrated goodness-of-fit test.

`comparison_to_fixedtail.tsv` compares the selected valid DSCB attempt with
the existing final-tail baseline using the 50-bin chi-square diagnostic and
full/shoulder mean squared pulls. These are screening diagnostics, not formal
weighted-MC goodness-of-fit p-values.

## Fixed-n candidate screen

The minimal identifiable candidate keeps the log-stable one-sided Crystal
Ball convolved with a Gaussian, fixes only `n = 100`, and floats `mean`,
`sigma`, `alpha`, and `Gsigma`. Run the same five points from final and legacy
starts with:

```bash
./sigfit/multistart_legacyseed_260824/run_focused_fixedn.sh fixedn100_v1
```

This is a candidate screen, not a nominal replacement. Require both starts to
reach a valid common basin, no floating-parameter boundaries, reduced coherent
residuals, and a consistent mass dependence before extending the fit.

## Full fixed-tail A/B

The full-grid follow-up retains the existing one-sided CB convolved with a
Gaussian and compares only the fixed final-tail and legacy-tail hypotheses.
It covers 22 masses in each of the four year-channel combinations. Prepare and
submit the 176 independent fits with:

```bash
./prepare_full_fixedtail_condor.sh fixedtail_full_v1
cd runs/fixedtail_full_v1
./submit_workflow.sh
```

After all jobs finish, run `./summarize.sh`. A candidate is eligible for the
NLL comparison only when status is zero, covariance quality is three, and no
floating core parameter is at its configured boundary. The region pull
metrics are secondary model-adequacy diagnostics, not formal p-values.

Build a new constrained fit from the predeclared strict-valid/lower-NLL rule:

```bash
python3 build_selected_fixedtail_fit.py \
  runs/fixedtail_full_v1 \
  ../AN_260826_fixedtail_likelihood_v1
```

This writes new fit tables and selected-fit plots but does not modify or
promote the existing 260710 nominal model.

Compare the resulting fit directly with the frozen legacy parameters using
the same signal MC and selected-fit ranges:

```bash
python3 compare_selected_to_frozen_legacy.py \
  ../AN_260826_fixedtail_likelihood_v2
```

The comparison writes per-mass NLL/residual plots, channel scans, parameter
overlays, and a machine-readable metric table.

## Legacy recovery decision

`fit_signal_multistart.C` provides two diagnostic modes without changing the
existing fixed-tail A/B:

- `fixed_tail_seeded` starts `mean`, `sigma`, and `Gsigma` from the selected
  table and fixes that table's `alpha` and `n`.
- `legacy_recovery` starts all five parameters from the legacy table and
  floats them with the original channel-dependent legacy bounds, except that
  the numerically stable evaluator requires `alpha < 0` and `n > 0`.

Both modes use the legacy fit range, the stabilized 8192-bin convolution, and
the current weighted unbinned likelihood. Their TSV output records the NLL at
the exact seed point and the improvement after minimization.

Focused smoke tests show that the legacy point is not a stationary point of
the stabilized likelihood. For `18Mustar` M500, the fixed-tail seeded fit moves
the core from the legacy values and lowers NLL by 227.6. Floating all five
parameters lowers NLL by 232.1 but reaches the `alpha` and `n` bounds with
`covQual=2`. For `18Estar` M250, the all-floating fit lowers NLL by 90.6 and
reaches the `n=200` bound. Narrow bounds or constraints would therefore force
the legacy result rather than reproduce it through minimization.

When the analysis decision is to retain legacy, restore the frozen parameter
tables directly:

```bash
python3 restore_legacy_signal_fit.py
```

The validated byte-identical copies are written under
`../AN_260826_legacy_restored/`. Regenerate signal workspaces before using
them; do not reuse workspaces built from another signal-fit table.
