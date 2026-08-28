# RooKeysPdf signal compatibility screen

This is a candidate-only technical and inference compatibility screen for a
continuous weighted KDE signal model. It does not replace
`260710rangefix_final`.

The first predeclared point is 2018 electron, 250 GeV. The KDE uses the full
v5 workspace observable range, positive signal-MC weights, symmetric boundary
mirroring, and the default RooKeysPdf bandwidth scale:

```text
mirror = MirrorBoth
rho = 1.0
```

Run the stage-1 workspace build with:

```bash
./sigfit/kde_gof_260825/run_stage1.sh stage1_m250
```

If stage 1 passes, run the focused candidate-versus-analytic Asimov profile
comparison with:

```bash
./sigfit/kde_gof_260825/run_stage2.sh stage1_m250
```

The optional second argument selects another focused mass without changing the
predeclared KDE settings, for example `stage3_m1000 1000`.

After inference compatibility passes, compare held-out predictive adequacy
using the same split seeds and adaptive validation bins as the histogram
screen:

```bash
python3 sigfit/kde_gof_260825/run_kde_cv.py \
  --label 18Estar --mass 250 --seed 26082512 --rho 1.0 \
  --output-dir sigfit/kde_gof_260825/runs/cv_m250
```

The output is diagnostic only. RooKeysPdf does not currently depend on the
Gaussian-constrained signal mean-scale nuisance, so technical or inference
compatibility alone cannot approve it as the production signal model.

## Focused result

The fixed `MirrorBoth`, `rho=1.0` candidate passed workspace serialization,
unit normalization, 2,000-event unbinned generation, and
`text2workspace.py` conversion at 2018 electron 250 and 1000 GeV. In the
same-background Asimov A/B check, the KDE and analytic controls recovered:

```text
mass   KDE r        analytic-control r
250    0.999970     0.999969
1000   0.9999978    0.9999980
```

Both models share the existing background-profile and Minos warnings. No new
KDE-specific central-value failure was observed.

Five-fold held-out validation used the same deterministic splits and adaptive
diagnostic bins as the earlier histogram screen. The KDE-to-nominal deviance
ratios were 0.479 for 2017 electron 250, 0.432 for 2018 electron 250, 0.516
for 2018 muon 250, 0.454 for 2017 muon 500, and 0.944 for 2018 electron 1000.
The maximum-fold tail statistic decreased by about one half at all four
low-mass points. At 1000 GeV it changed from 1.14 to 1.38. This supports
continuing the KDE candidate evaluation but does not approve a production
replacement.

The next required gate is a nuisance-aware KDE whose horizontal transformation
reproduces the final workspace's signed scale shifts. It must demonstrate the
expected `-1`, `0`, and `+1` peak response and repeat the focused Combine A/B
check before any wider mass scan.

The first electron-only response implementation can be run at 250 GeV with:

```bash
./sigfit/kde_gof_260825/run_scale_response_m250.sh scaleaware_m250
```

It evaluates the KDE at the nominal coordinate
`mllg / scale_factor(theta)`, using the same signed up/down relative shifts as
the final v5 workspace. The validator requires unit RooFit normalization and
agreement between the expected and measured relative PDF-mean shifts at
`theta=-1` and `theta=+1`.

After the direct response passes, run the nuisance-unfrozen focused Combine
A/B with:

```bash
./sigfit/kde_gof_260825/run_scale_combine_m250.sh scaleaware_m250
```

The focused 2018 electron 250 GeV response passed. The workspace uses
`egm_scale_up_rel=+0.0031950595` and
`egm_scale_down_rel=-0.0018813949`, and the signal PDF directly depends on the
floating `egm_scale_2018` variable. The measured PDF-mean shifts were
`+0.0030996` and `-0.0018252`; all three RooFit integrals were one. The modes
at `theta=-1,0,+1` were 747.5, 749.0, and 751.5 GeV. In the nuisance-unfrozen
Asimov check, the scale-aware KDE recovered `r=0.999974` and
`egm_scale_2018=-2.3e-5`; the analytic control recovered `r=0.999969`.

This closes the first electron M250 implementation gate. The final nominal is
unchanged. Before a wider mass scan, implement and test the two independent
EGM and muon momentum-scale responses in one focused muon workspace.

Before that expansion, compare the analytic horizontal response directly with
the actual 2018 electron EGM-shifted signal MC:

```bash
./sigfit/kde_gof_260825/run_shifted_mc_comparison_m250.sh scaleaware_m250_v1
```

This comparison uses `mllgEGMsd` and `mllgEGMsu` from the official M250 signal
tree. The predeclared acceptance criteria are evaluated separately for the up
and down variations: the varied response must improve the weighted deviance
relative to the nominal response, the total-variation distance to the shifted
MC KDE must not exceed 0.02, and the relative mean shift must agree within the
larger of `1e-4` and 20% of the shifted-MC mean shift. A failure rejects the
simple horizontal-rescaling response; it is not a reason to tune these
thresholds after inspecting the result.

The M250 comparison range is fixed to the same 350--4750 GeV interval used to
derive the analytic scale-shift coefficients. Results and the resulting model
decision are:

```text
variation  actual mean shift  response mean shift  deviance ratio  TV distance
down       -0.0028472         -0.0017374           0.9676          0.00261
up         +0.0103389         +0.0029509           1.0021          0.00649
```

The down response improves the deviance, but its mean-shift difference
(`0.00111`) exceeds the allowed `0.000569`. The up response marginally worsens
the deviance and its mean-shift difference (`0.00739`) exceeds the allowed
`0.00207`. Both total-variation distances pass. The matched-range comparison
therefore fails the predeclared combined criteria.

The fit-table coefficients describe shifts of the fitted analytic peak
parameter, while the actual up/down branches have a nonuniform response across
the broad, asymmetric distribution. The simple global horizontal-rescaling KDE
is not advanced to a mass or channel scan. The next candidate, if pursued,
must morph the nominal KDE toward KDEs built from the actual up/down branches
and then repeat the direct-response and Combine compatibility gates. The
production nominal remains `260710rangefix_final`.

## Actual shifted-KDE morph proof-of-concept

The focused 2018 electron M250 fallback builds three continuous RooKeysPdf
components directly from `mllgEGMsd`, `mllg`, and `mllgEGMsu`. A positive
piecewise `RooAddPdf` interpolation places them at
`egm_scale_2018=-1,0,+1`; values outside this interval are capped at the
corresponding endpoint template. Run the complete focused technical and
Asimov A/B check with:

```bash
./sigfit/kde_gof_260825/run_shifted_kde_morph_m250.sh kdemorph_m250_v2
```

The technical gate requires exact endpoint reproduction within a
total-variation tolerance of `1e-4`, unit normalization and nonnegative finite
values over `theta=-5,...,+5`, workspace reload, event generation, and
`text2workspace.py` compatibility. The final two commands compare the morph
candidate and unchanged analytic model against their own background-profiled
Asimov datasets. This is a one-point feasibility test, not a production-model
change.

An initial `RooMomentMorph` implementation is retained in the ignored
`kdemorph_m250_v1` run directory as a failed diagnostic. It reproduced all
three endpoint KDEs and remained positive, but its numerical normalization at
an intermediate nuisance value differed from one by `0.00137`, so it was not
passed to Combine.

The positive piecewise implementation in `kdemorph_m250_v2` passes the focused
feasibility gate. It reproduces all three input KDEs with endpoint
total-variation distance zero, has RooFit integral one and positive finite grid
values at every tested nuisance value from `-5` through `+5`, reloads from
ROOT, generates events, and converts with `text2workspace.py`. In the final
Combine workspace, `shapeSig_signal_eeg` is a `RooAddPdf` that depends on the
nonconstant `egm_scale_2018` nuisance.

The background-profiled Asimov central values are:

```text
model                 fitted r    fitted egm_scale_2018
shifted-KDE morph     0.999970    -1.50e-6
analytic control      0.999969    -2.89e-7
```

Both fits have encoded status 300 and recover the central value. Both also
share the existing failed MINOS uncertainty (`rErr=0`, `covQual=0`), so the
focused central-recovery gate passes while the uncertainty-quality gate does
not. This establishes one-point technical feasibility; it does not approve a
production replacement or a wider mass/channel scan. The production nominal
remains `260710rangefix_final`.

The same frozen electron configuration can be tested at another mass without
changing M250 outputs:

```bash
./sigfit/kde_gof_260825/run_shifted_kde_morph_18e.sh kdemorph_18e_m500_v1 500
./sigfit/kde_gof_260825/run_shifted_kde_morph_18e.sh kdemorph_18e_m1000_v1 1000
```

Each run uses the mass-matched v5 workspace, datacard, and official nominal and
EGM-shifted signal-tree branches. KDE smoothing, morph interpolation, nuisance
range, Combine options, and acceptance thresholds remain fixed from the M250
test.

The 2018 electron M500 and M1000 tests are complete:

```text
mass  technical  morph fitted r  control fitted r  focused A/B
250   pass       0.999970        0.999969          pass
500   pass       0.999989       -5.000000          fail (control boundary)
1000  pass       0.9999978       0.9999980         pass
```

At all three masses the morph workspace reproduces the actual down, nominal,
and up KDE endpoints exactly, remains normalized and positive over the tested
nuisance range, preserves the final-workspace nuisance dependency, and
recovers the injected central signal strength. The M500 analytic control alone
reaches the configured `r=-5` boundary under the common strategy-0 command. A
paired strategy-1 retry was also made for both M500 models; both fits failed,
so strategy 1 is not adopted as a rescue. M500 is therefore a baseline
minimization exception, not evidence of a shifted-KDE morph failure.

M250 and M1000 still share the existing MINOS uncertainty failure, and the
M500 comparison has no valid common-control central result. These tests support
the technical portability of the morph construction but do not yet justify a
full mass/channel production or a change to the final nominal model.

## M1000 profile-likelihood uncertainty diagnostic

The M1000 MINOS failure is not caused by a missing likelihood crossing. Fixed
Dijet and VV `MultiDimFit --algo grid` scans both have their minimum at `r=1`
and give nearly identical linearly interpolated 68% intervals:

```text
fixed background   lower crossing   upper crossing
Dijet              0.74376          1.26544
VV                 0.74365          1.26546
```

The fixed Atlas scan is invalid: its initial fit reaches the configured `r=4`
upper boundary and most scan points fail. It is not used to quote an interval.
Negative-`r` points also eventually fail because the expected density becomes
negative in sparse bins. These failures occur below the valid lower crossing.

A floating-envelope grid scan over `0 <= r <= 2` with 81 points succeeds at
all points. It has best fit `r=1.00000` and the 68% profile interval
`[0.74196, 1.26748]`. In contrast, FitDiagnostics MINOS still reports the
lower boundary after restricting `r >= 0`, and it also fails when the Dijet
index is fixed. Therefore `rErr=0` here is a FitDiagnostics MINOS failure, not
evidence that the profile interval is open.

Use the floating-envelope `MultiDimFit` grid and the
`deltaNLL=0.5` crossings for this uncertainty diagnostic. Do not substitute
`robustHesse`, a narrower range, or a boundary-derived FitDiagnostics error for
the profile interval. This diagnostic does not alter the final nominal signal
model.

An efficient non-grid solution is also validated. Plain
`MultiDimFit --algo singles` calls MINOS and reproduces the failed lower error,
but adding `--robustFit 1` invokes Combine's robust crossing finder:

```bash
combine -M MultiDimFit combined_18Estar_m1000_kdemorph.root \
  -n _envelope_singles_robust \
  -t -1 --expectSignal 1 \
  --algo singles --cl 0.68 \
  --rMin 0 --rMax 2 \
  --robustFit 1 \
  --cminDefaultMinimizerStrategy 0
```

It returns best fit `r=1.00000` and the 68% interval
`[0.74510, 1.26639]`, consistent with the 81-point floating-envelope grid
within the grid spacing. Use robust singles for routine profile intervals and
retain a representative grid scan as validation. `robustFit` is a
profile-crossing algorithm and must not be confused with `robustHesse`, which
only changes covariance estimation.

The same robust-profile check at M250 and M500 gives:

```text
mass/model       best r    68% profile interval
M250 morph       1.000     [0, 2.161] (one-sided at the physical boundary)
M500 morph       1.000     [0.4322, 1.4456]
M500 control     0.000     [0, 0.0209] (invalid baseline recovery)
M1000 morph      1.000     [0.7451, 1.2664]
```

For M250, a 41-point grid over `0 <= r <= 3` confirms the upper crossing near
`2.165`. At `r=0`, `deltaNLL` is about `0.252`, below the 68% threshold of
`0.5`, so no lower crossing exists in the physical range. The robust-singles
boundary result is therefore a valid one-sided interval, not a failed
uncertainty calculation. The M500 morph interval is also valid, while the
analytic control remains a separate minimization pathology and must not be
used as an A/B uncertainty reference.
