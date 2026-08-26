# Agent Context

This repository contains helper tools for the CMS Run-2 excited lepton
(`llgamma`) analysis. Current work is centered on bias-study validation,
signal/datacard utilities, and final limit plotting.

## Workspace

Primary repo path:

```bash
/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

Legacy reference path used for imported scripts and comparisons:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools
```

Before editing, always check:

```bash
git status --short --branch
```

This worktree is often dirty. Do not revert unrelated user changes. Generated
outputs should stay out of commits unless explicitly requested.

## Temporary Files

The user authorizes `/u/user/yulee/tmp` (`~/tmp`) for temporary scratch files.
Use that directory when a task needs temporary storage outside the repository
or when the system `/tmp` sandbox is unsuitable. Do not treat it as a location
for tracked source files or final analysis outputs, and only remove temporary
files that Codex created for the current task.

## Required Skill

For bias-study work, load and follow the local skill:

```text
/u/user/yulee/.codex/skills/cms-bias-study/SKILL.md
```

Use it when touching:

- fixedMC bias-study setup generation;
- background seed tables;
- `atlas`, `vv`, `dijet`, or `dijet3` truth/model debugging;
- Combine toy or FitDiagnostics failures;
- median-pull or mass-point pathologies.

Important bias-study rule from the skill: after seed-table changes, regenerate
a fresh setup directory; do not reuse old workspaces/datacards.

## Runtime Environments

Use CMSSW for ROOT, RooFit, Combine, datacards, and limits:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools
```

Use the `llgm` Python environment for Python plotting and setup scripts:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

For matplotlib in sandboxed/noninteractive runs:

```bash
export MPLCONFIGDIR=/tmp/matplotlib-$(id -u)
mkdir -p "$MPLCONFIGDIR"
```

## Main Entry Points

Bias-study setup:

```bash
python3 make_bias_setup.py --help
python3 utils/datacard_builder.py --help
python3 utils/workspace_builder.py --help
python3 summarize_bias_closure.py --help
```

Final limit workflow:

```bash
limit/make_datacards_eeg_1718.sh
limit/make_combine_cards_1718.sh
limit/run_combine_limits.sh
python3 limit/draw_limits.py --help
```

Common diagnostic scripts:

```bash
run_plot_fit_bias.sh
run_plot_fit_bias_topn.sh
run_profile_scan.sh
run_profile_scan_compare.sh
run_fitdiag_retry.sh
```

## Current Signal-Fit Nominal

The current nominal signal-fit set is the stabilized `260710rangefix_final`
version. Use this as the AN/final signal-shape reference unless the user
explicitly asks to compare against older signal fits.

Final AN-ready files:

```bash
sigfit/AN_260710_sigfit_final/
sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg17EstarfitResult.txt
sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg17MustarfitResult.txt
sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt
sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18MustarfitResult.txt
```

AN plots live in:

```bash
sigfit/AN_260710_sigfit_final/parameter_plots/
sigfit/AN_260710_sigfit_final/multipanel_plots/
sigfit/AN_260710_sigfit_final/checks/
```

Intermediate 260710 signal-fit scans and stabilization outputs were archived,
not deleted:

```bash
sigfit/archive_260710_range_scan/
sigfit/archive_260710_intermediate/
```

When applying this signal fit to bias studies, pass the appropriate final
`fitResult.txt` via `make_bias_setup.py --sigfit` and regenerate a fresh setup
directory; do not reuse old workspaces/datacards.

When applying it to limits, regenerate the signal workspaces first, then rebuild
datacards and Combine outputs. Also ensure signal shape/mean systematic tables
use the same final nominal signal-fit basis; some limit helper scripts still
default to `230220mllg...fitResult.txt` naming.

## Current Limit Systematics State

The final scale-shift fit production based on `260710rangefix_final` is:

```bash
sigfit/AN_260710_scale_shift_final_v3/
```

It contains 12 `fitResult.txt` files and 264 fitted mass/variation points. The
validation result is `bad fits: 0`. Do not use the incomplete or failed
`AN_260710_scale_shift_final` and `AN_260710_scale_shift_final_v2` directories.

The scale-shift fitter and runner are:

```bash
sigfit/fit_signal_scale_final.C
sigfit/run_260710_scale_fits.sh
```

Stable utilities for the remaining signal-variation fits are:

```bash
sigfit/fit_muon_resolution_from_hist.C
sigfit/fit_signal_variation_stable.C
```

Scale fits keep the final nominal line shape fixed and fit the shifted mean.
Five points require a conditional large-`n` RooCBShape regularization after the
unmodified nominal-parameter fit fails numerically. The fallback is recorded in
the v3 run log. Passing points retain the original final nominal `n`.

`prepare_signal_shape_systematics.py` accepts separate shifted and nominal
directories via `--signalfit-dir` and `--nominal-dir`. Resolution yield lnN
assignments are read from `limit/resolution_yield_lnN_AN_table12.tsv`. The
current corrected table is:

```bash
limit/AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv
```

This table has 88 rows, no missing inputs, and all rows have status `ok`. Its
scale columns use v3 shifted fits and the final `AN_260710rangefix_final`
nominal fits. A scale entry is the signed relative shift of the fitted signal
mean in an up/down scale variation with respect to the nominal fitted mean; it
is a parametric signal-shape nuisance, not an event-count variation. Its
resolution columns use AN Table 12 signal-normalization assignments:
`1.01` EGM for `eeg`, and conservative `1.001` EGM and muon values for the
effects reported as `<0.1%` in `mmg`. They are not derived from fitted-mean
shifts. The v3 table is retained only as the pre-correction audit input.


When documenting or presenting these uncertainties, call only
`egm_scale_<year>` and `muo_scale_<year>` signal-shape nuisances. They are
Gaussian `param 0 1` nuisances that move the signal-PDF mean in the final v5
workspace. The current `egm_res_<year>` and `muo_res_<year>` entries are
signal-yield `lnN` nuisances; `sigma` and `Gsigma` remain fixed. Do not describe
or plot the resolution terms as width morphing unless the Combine workspace is
changed to implement and constrain an explicit width dependency.

The preferred implementation-evidence plot evaluates the final v5 workspace
at nuisance values `-1`, `0`, and `+1`, unit-normalizes the three signal PDFs,
and includes a varied/nominal ratio panel. Use `eeg` EGM scale and `mmg` muon
momentum scale as the main two-panel example; an `mmg` EGM-scale panel is an
optional appendix check. A unit-normalized resolution-shape plot is not useful
for the current model because the `lnN` nuisance changes only the signal yield;
show its `1.01` or `1.001` normalization assignment instead.

Do not claim that a shape uncertainty is included merely because shifted
samples were fitted. Require evidence of the final workspace dependency, the
matching Gaussian nuisance in the v5 datacard, an unfrozen Combine command, and
either a direct `+/-1 sigma` workspace response or a validated impact scan. The
current presentation evidence is under
`presentation_export_20260810/04_systematics/02_final_workspace_scale_nuisance_response.*`
and `shape_nuisance_implementation_audit.md`. The validated `eeg` impact checks
EGM nuisances; no validated `mmg` impact ranking exists yet.

The 264-row resolution integral diagnostic is complete. EGM migration is zero;
the largest muon migration is below `2e-7` and is numerical precision. This is
not a shifted-selection acceptance calculation and does not replace the AN
assignments.

The v4 shape-workspace file production is complete: each of
`2017e`, `2018e`, `2017m`, and `2018m` contains 22 ROOT workspaces. The v5
background-decorrelated workspace production is also complete with 22 ROOT
workspaces in each year-channel combination. The v5 datacard stage contains 44
cards per channel and `combined_v5/` contains 22 combined cards per channel.

The final v5 blind expected-limit production is complete. Both
`outputs_v5/eeg` and `outputs_v5/mmg` contain 22 ROOT results and 22 Combine
logs. All 44 ROOT files contain five finite, ordered expected quantiles, and no
production log contains the configured fit-failure signatures. The extracted
tables and plots are:

```bash
limit/AN260710_limit_20260710/tables_v5/{eeg,mmg}/
limit/AN260710_limit_20260710/plots_v5/
```

These results were produced with `--run blind`; there are no observed limits.
Use v5 for the final 2017+2018 expected result. Older `tables/`, `plots/`, and
v4 Combine outputs are retained only for comparison and audit. The v5 mass
jobs can be reproduced with:

```bash
limit/run_combine_limit_condor_job.sh
limit/submit_combine_limits_condor.sh
```

The existing workspaces under
`limit/AN260710_limit_20260710/shape_workspaces/` predate the v3 scale table and
must not be reused for the next final datacard production.

Use `limit/recompute_resolution_yields.py` for the available mass-point
integral cross-check. Its result is post-selection `Mllg` range migration, not
a shifted-selection acceptance calculation, and it is not a datacard input.

## Current Theory Input Decision

Retain the existing published NLO k-factor because this analysis does not
introduce an updated k-factor calculation. The limit workflow may use the
repository theory table only as the implementation of that unchanged
published input. Record the original publication or analysis-note citation in
the AN and paper; do not describe the lack of a new author response as an open
numerical uncertainty or substitute a newly derived value without an analysis
decision.

The recovered multiple-Lambda source is the ignored local workbook
`Cross-section_230626.xlsx`, sheet `Compositeness scale_230626`, with SHA-256
`17ee03aa5f1f7cd1c6c74c37ebb626d4629f02f48c5bbc1f5b5f248c5ed821aa`.
Its tracked normalized derivative is:

```text
limit/theory_grid_compositeness_230626_nlo.csv
```

Generate and validate it with:

```bash
python3 limit/extract_compositeness_theory_grid.py --force
python3 limit/extract_compositeness_theory_grid.py --check
```

The CSV preserves 149 recovered workbook rows at 11 masses, flags the seven
`Lambda < M*` rows as invalid, and records six cached-average audit flags where
Excel excluded numeric-looking text cells from `AVERAGE`. Preserve the cached
workbook averages for legacy reproducibility; do not silently replace them.
Apply `KFACTOR_BY_MASS` exactly once. The 11-mass grid is incomplete relative
to the final 22-mass limit grid. In the default grid mode, do not interpolate
missing masses or extrapolate unbracketed Lambda values. Partial grid plots are
diagnostic only.

The audited legacy inverse-power coefficients are tracked in
`limit/legacy_compositeness_power_fits_230626.csv`. The explicit
`draw_compositeness_limits.py --conversion-mode legacy-power` mode reproduces
the rounded mass-specific workbook formulas at the 11 available masses through
5000 GeV. It may extrapolate in cross section as the legacy workbook did, but
must record each extrapolated quantile in CSV/JSON. Audit plots show the legacy
conversion label by default. Following the analysis-team presentation
decision, presentation plots may pass `--hide-conversion-label`; this suppresses
only the on-figure note and must not remove or alter the CSV/JSON provenance.
The coefficient source uses cached workbook `average[fb]` values before the
retained NLO k-factor, so this mode remains an audit reproduction rather than a
replacement theory calculation. Do not synthesize a 5500 or 6000 GeV fit; the
legacy 6000 GeV point was a separate manual prescription.

When that exact historical endpoint is explicitly requested, use
`--include-legacy-manual-6000` with `--conversion-mode legacy-power`. Its
tracked source is `limit/legacy_compositeness_manual_points_230719.csv`; the
output must record that the 6000 GeV row reuses the 5000 GeV cross-section
limit, and it must not create a 5500 GeV point. Compositeness plots start their
x-axis at 250 GeV by default. If the on-figure conversion note is suppressed,
the presentation caption or accompanying documentation must still identify the
manual endpoint before the 6000 GeV version is used outside an internal check.

The current Full Run 2 presentation workflow writes two compositeness variants
per channel. `compositeness_fullrun2_{eeg,mmg}_m5000` stops at the highest mass
with an actual provisional 2016+2017+2018 combined limit and adds no manual
endpoint. `compositeness_fullrun2_{eeg,mmg}_m6000_legacy_manual` is a separate
legacy-comparison version using the tracked manual endpoint. Both use a
0--50 TeV vertical range with 5 TeV major and 1 TeV minor ticks, matching the
legacy plot. The plot script supports `--x-max` and filters both the conversion
input and sidecar mass inventory at that value.

`limit/draw_compositeness_limits.py --include-lambda-below-mass` may be used
to retain bracketed results in the hatched `Lambda < M*` region for explicit
legacy-style diagnostics. It must remain opt-in, must preserve the
no-extrapolation rule, and must record the affected masses in CSV/JSON. It
does not authorize inventing missing 5500/6000 GeV theory points or silently
reproducing the legacy manual 6000 GeV prescription.

Against the current v5 blind expected limits, validated five-quantile coverage
is 10/22 masses for `eeg` and 3/22 masses for `mmg`.

## Current Limit Impact State

`limit/run_impacts.sh` performs blind signal-plus-background Asimov impacts by
default with `--expectSignal 1` and `r = 0--5`. It keeps the background-shape
and normalization `flatParam` variables profiled but excludes them from the
one-parameter impact scans because they do not have Gaussian one-sigma
crossings. The runner uses robust pre-scan/fallback options and validates that
the initial MultiDimFit result contains finite interior lower and upper
crossings before launching nuisance fits. Do not re-enable
`--protectUnbinnedChannels` for this unbinned envelope; its thousands-bin
conversion produced a flat boundary interval in the low-mass muon test.

The validated electron impact result is:

```bash
limit/AN260710_limit_20260710/impacts_v5/eeg250_s1/
```

Its final JSON contains all 18 constrained nuisances, no invalid impacts, and
best-fit `r = 0.99995`. The largest impacts are approximately `0.0262` from
`lepsf_2017`, `0.0238` from `phoid_2017`, and `0.0153` from `pdf_2017`. The
background-only `eeg250_systonly` result is diagnostic only: at `r = 0`, signal
systematic impacts are nearly zero and it must not be used for the AN ranking.

No low-mass muon impact result is validated yet. Do not use either failed
directory:

```bash
limit/AN260710_limit_20260710/impacts_v5/mmg500_s1/
limit/AN260710_limit_20260710/impacts_v5/mmg500_s1_retry/
```

The first produced a zero-entry initial-fit ROOT file with `r` in `[-5, 5]`. The
second used `--protectUnbinnedChannels`; its apparent three-entry initial fit
only returned the configured boundaries `r = 0` and `r = 5`, and its nuisance
fits failed. The next clean target is `mmg500_s1_unbinned`, using the current
runner, `--minimizer-strategy 1`, no protection/binning option, and a fresh
directory. Validate the initial interior crossings and all 22 JSON nuisances
before labeling it complete.

## 2016 Scope

The current AN and validated limit production cover 2017+2018 data only, with
`101.2 fb^-1`. Recovered 2016 counting cards exist externally through 5000 GeV.
Their rounded observations and process rates agree with the final publication,
and the 24-point 2016-only `AsymptoticLimits` reproduction agrees with the
vector-digitized AN-2017/338 v15 curve within 5.254%. Three recovered nuisance
values remain inconsistent with the final publication table: `lep_sf_eeg` is
1.0% in the card versus 2.5% in the publication, and `pho_sf` is 1.0% versus
1.5% in both channels. Do not silently edit these values. The recovered cards
remain provisional until the analysis team either confirms them as the
authoritative statistical input or supplies the final card-production
explanation/model with recorded SHA-256 provenance.

The temporary Full Run 2 workflow restoration is complete under the explicitly
authorized provisional policy. It preserves the recovered 2016 nuisance
values, applies the reviewed luminosity split, and keeps all other 2016
nuisances independent of 2017+2018. The preparer produced 12 `eeg` and 12 `mmg`
cards, representative `text2workspace.py`/limit checks passed, and all 24 blind
expected Condor results contain five finite ordered quantiles with no configured
failure signature. These files and plots are workflow tests with
`physics_use=forbidden`, not physics results:

```text
limit/AN260710_limit_20260710/combined_fullrun2_workflow_test_v1/
limit/AN260710_limit_20260710/outputs_fullrun2_workflow_test_v1/
limit/AN260710_limit_20260710/plots_fullrun2_workflow_test_v1/
```

Promotion to a reviewed Full Run 2 expected result requires all of the
following, not only a successful Combine scan:

1. Approve the authoritative 2016 card content and manifest hashes, including
   resolution of the three publication-table discrepancies.
2. Classify every 2016 nuisance as correlated, same-name uncorrelated, or
   explicitly 2016-only, while preserving the reviewed luminosity policy.
3. Confirm the signal-normalization, branching-fraction, k-factor, process, and
   counting-versus-shape conventions across the 2016 and 2017+2018 models.
4. Regenerate fresh reviewed cards under `combined_fullrun2_v1`, validate
   representative electron and muon workspaces, then run and validate all 24
   blind expected limits.
5. Perform the representative asymptotic-versus-toy checks required by the CMS
   statistical-validation principles below.

There is no recovered 2016 card at 5500 or 6000 GeV. The mass-dependent mixed
plot may use validated 2017+2018 v5 results there only when its provenance
records the dataset transition. Do not call those two points 137.1 fb^-1 Full
Run 2 limits. The clean Full Run 2 compositeness presentation therefore stops
at 5000 GeV; the 6000 GeV manual legacy-comparison plot is separate.

This is a statistical-combination task rather than a reason to redo the
published 2016 analysis, and it is not an unchecked `combineCards.py`
invocation.

For the 2016+2017+2018 luminosity treatment, use the analysis-team-provided CMS
luminosity Twiki three-parameter recommendation exactly:

```text
lumi_13TeV_1516_I      2016=1.0118  2017=-       2018=-
lumi_13TeV_151617_I    2016=1.0004  2017=1.0055  2018=-
lumi_13TeV_15161718_I  2016=1.0035  2017=1.0061  2018=1.0084
```

The `15` embedded in these Twiki nuisance names does not add 2015 data to this
analysis and can be ignored when defining the dataset scope. Retain the names
for provenance: in this combination the `1516` component acts on 2016 only,
`151617` acts on 2016 and 2017, and `15161718` acts on all three included years.
Replace the legacy 2016 `lumi 1.025` row and the v5 `lumi_2017`, `lumi_2018`,
and `lumi_cor1718` rows with these components; never add the components on top
of the old luminosity terms. `limit/prepare_full_run2_combination.py` performs
this replacement and must fail on missing, changed, duplicate, or additional
luminosity rows.

## External Reviews And Documentation

Keep analysis-production status separate from external approval and document
closure. The current remaining items are:

- obtain the electron-trigger scale-factor green light and answer the question
  about the post-scale-factor data/background agreement;
- complete the CMS Statistics Committee review questionnaire;
- confirm the ANv3 comment status with the previous analysis team and close any
  unresolved comments;
- document the provenance of the existing muon-trigger assignments and the
  legacy 5500/6000 GeV systematic inputs;
- regenerate and validate multiple-Lambda curves, the `m* = Lambda` benchmark,
  and compositeness-scale limits;
- update the existing AN and paper drafts with the recovered analysis; and
- complete a representative `mmg` nuisance-impact validation.

## Analysis Reporting Terminology

- Use `electron-trigger scale factor` or `electron-trigger SF` for the
  correction applied to simulated events, and use `electron-trigger
  scale-factor green light` for the corresponding remaining item. Do not
  shorten this to
  `electron-trigger efficiency` or `trigger efficiency`: an efficiency is
  measured separately in data or simulation, whereas the scale factor is their
  ratio, `SF_trig = epsilon_data / epsilon_MC`.
- Describe the associated nuisance as the `uncertainty associated with the
  electron-trigger SF` or, when discussing its measured effect, the
  `electron-trigger-SF-induced signal-normalization variation`.
- Do not infer the nominal MC trigger selection from the presence of an SF.
  State whether the emulated HLT decision is required in MC only after checking
  the analyzer; otherwise explicitly mark that implementation detail as
  unverified.
- In slides and scripts, state the required fact directly. Do not add an
  unsolicited contrast, rebuttal, defense, or justification such as `not X but
  Y`, `rather than`, `only`, or `instead` unless the distinction is necessary
  to define the analysis or answer an actual review question.
- Do not introduce evaluative words such as `imperfect`, `stable`, `safer`, or
  `dominant` unless they are supported by a stated test or quantitative result.
  Avoid wording that creates a new concern and then answers it.
- Do not append implementation context, completion qualifiers, or anticipated
  Q&A merely because it may be useful. Preserve the original claim, scope, and
  status; add context only when the user requests it or the sentence would
  otherwise be technically ambiguous.

- Prefer `year-channel combination` for one of `2017e`, `2018e`, `2017m`, and
  `2018m`; use `category` only when referring to an actual statistical-model
  category.
- Use `pseudo-experiment` or `toy dataset`, not `entry`, for one generated bias
  toy. Use `fit row` only for a row stored in a FitDiagnostics tree.
- Use `expected signal event count` or `signal normalization` when `yield`
  could be confused with a fitted peak position or a table row.
- Define `inclusive median pull` as the median over all toys with a valid pull;
  it is not an inclusive physics sample.
- Define `clean median pull` as the median over the good-fit-status subset and
  label it as a robustness check.

## Long-Running Jobs

- The user runs 100-toy productions, full mass scans, and multi-minute local
  Combine/ROOT jobs. Codex should prepare the patch, exact command, expected
  outputs, and validation command, then analyze results after the user reports
  completion.
- Codex may run a focused diagnostic of at most 20 toys when it is expected to
  finish quickly. State the scope first and do not expand it into production
  without explicit user approval.
- Do not wait on long Condor, ROOT, Combine, or full-grid production jobs in a
  long polling loop.
- Before starting a local ROOT, Combine, signal-fit, datacard, plotting, or
  full-grid command that may take several minutes, ask the user whether Codex
  should run it now. If the user should run it instead, provide the exact
  command, expected outputs, and validation commands.
- For local full-production commands that are expected to take many minutes
  (for example full signal-fit regeneration), do not stay attached and wait for
  completion. Provide the exact command, output paths, and post-run validation
  commands so the user can run it directly.
- After submitting a DAG or batch workflow, do one short status check and report
  the DAG/cluster IDs plus the expected completion criteria.
- If the user asks for a follow-up while jobs are running, check `condor_q` and
  output file counts once, then stop unless the jobs are already complete.
- Only run summary/plotting commands after the expected outputs are present.

## Bias-Study Notes

### Orthogonal-Dijet 300-Toy Validation

The strategy-0 validation for the 2018 electron orthogonal-Dijet setup is
complete. The validated fresh setup directories are:

```bash
ws_18e_dj_ortho_250-6000_t300_seed654321_s0/
ws_18e_vv_ortho_250-6000_t300_seed654321_s0/
ws_18e_at_ortho_250-6000_t300_seed654321_s0/
```

All three use the final `AN_260710rangefix_final` 2018 Estar signal fit, the
`dimensionless_rawmapped_fixed_endpoint_orthodijet` background basis, 300 toys,
independent toy seed `654321`, and explicit
`--fixedmc-m2000-dijet-strategy 0`. The 22-point grid is 250--5000 GeV in
250-GeV steps plus 5500 and 6000 GeV. Each truth setup produced 22 workspaces,
66 toy outputs, 198 canonical FitDiagnostics outputs, six additional 250-GeV
stage-1 diagnostic outputs, and three median-pull plots. The VV POST node had a
transient ROOT bus error after the fits completed; rerunning only
`make_pull_hists.sh` and `plot_median_pull.sh` completed successfully.

All fixed-model median pulls are within `|median pull| < 0.5`. The largest
absolute values are 0.35 for Dijet truth, 0.34 for VV truth, and 0.314 for
Atlas truth. A direct audit of all 178,200 `tree_fit_sb` rows found bad encoded
fit status in 1,283/59,400 Dijet-truth rows, 5/59,400 VV-truth rows, and
68/59,400 Atlas-truth rows. For Dijet truth this splits into 526/39,600 fixed
fits (1.33%) and 757/19,800 Envelope fits (3.82%); the worst fixed file is
250-GeV 0s VV at 22/300 (7.33%). Current median-pull histograms include rows
with bad status when their uncertainty is defined, so final reporting must
show the bad-status fractions and compare inclusive versus clean medians.

Seven Dijet-truth rows have zero `rErr` and status `-1`: four fixed-fit rows
(500-GeV 0s VV/Atlas and 250-GeV 2s VV/Atlas) and three Envelope rows. Clean
fixed-fit medians remain below 0.5, with maximum absolute values 0.371 for
Dijet truth, 0.339 for VV truth, and 0.343 for Atlas truth. The M2000 fixed
Dijet strategy-0 fits themselves are clean in both VV and Atlas truth:
1,800/1,800 rows have valid status and nonzero uncertainty. Strategy 0 is
therefore validated for M2000. The 2018 electron fixed-model closure passes
the `|median pull| < 0.5` criterion for both inclusive and clean samples. Use
the inclusive result as primary, the clean result as a robustness check, and
always report bad-status and invalid-error fractions explicitly.

`make_bias_setup.py` supports `--toy-seed`; use an explicit seed for independent
validation productions. The code default for the M2000 fixed Dijet fit is the
validated strategy 0; strategy 1 remains available only for explicit A/B
diagnostics. The earlier 100-toy orthogonal results are reference results; use
these 300-toy directories for the final strategy decision.

### Current Fixed-Endpoint F-Test Status

The M250 weighted-MC tests with 30 logarithmic bins do not universally select
order 2. The primary Pearson/F-test favors order 2 over order 1 for every
year-channel and family. For order 2 versus order 3, 2017e, 2017m, and 2018m
keep order 2, but 2018e favors order 3 for Dijet, VV, and Atlas with p-values
0.0383, 0.00750, and 0.00576. The 2018e order-3 coefficients are interior and
the fits have acceptable status/covariance quality, so do not dismiss this as
a boundary or minimizer failure.

The weighted pseudo-likelihood ratio and the 2018e 10% data likelihood-ratio
cross-check do not favor order 3. Retain fixed-endpoint order 2 as the common
final nominal for all four year-channel combinations: it gives adequate fit quality, avoids
adding a channel-specific deformation based on one approximate binned
weighted-MC test, and passes the complete four-channel 1000-toy closure. The
2018e result is a disclosed diagnostic exception, not a requirement to use
order 3. Do not claim that every F-test chose order 2; state instead that order
2 was retained as the common nominal after considering F-test, fit-quality,
parsimony, complementary checks, and bias closure together. A predeclared
binning/MC-stat scan or order-3-truth closure may be run as an optional
robustness study, but it is not a blocker for the nominal order-2 choice and
must not be used for post-hoc tuning.

### Final 1000-Toy Validation

Use 300-toy scans to choose and freeze the background basis and fit strategy.
Use a fresh 1000-toy production for the final statistical validation when a
300-toy result is close to the `|median pull| = 0.5` threshold or its bootstrap
interval crosses that threshold. Increasing the toy count reduces Monte Carlo
uncertainty; it does not repair a biased fit, so do not use 1000 toys to average
away a reproducible pathology.

Final productions must use deterministic per-job toy seeds:

```bash
--toy-seed <positive-channel-base-seed> --toy-seed-mode per-job
```

`per-job` derives the actual GenerateOnly seed from the base seed plus channel
tag, truth model, mass, and injection. The corresponding FitDiagnostics row
must use the exact same derived seed and toy filename. Keep `fixed` as the
backward-compatible mode for reproducing an old setup, but do not use one fixed
seed for every mass/injection job in a new final production. Use a different
base seed for each channel and verify that all generated toy-job seeds are
globally unique before submission.

The validated final configuration is four channels times three truth models,
using the frozen `dimensionless_rawmapped_fixed_endpoint_orthodijet` basis,
fixed VV/Atlas endpoint 10, order 2, M2000 Dijet strategy 0, and the final
`AN_260710rangefix_final` signal fits. The fresh setup directories are:

```bash
ws_{17e,17m,18e,18m}_{dj,vv,at}_o_t1k/
```

They are generated by `prepare_all_channels_1000toy.sh` with channel base seeds
`910017`, `910027`, `910018`, and `910028`. The setup-generation audit requires
12 directories, 22 workspace macros/cards per directory, 66 toy jobs and 198
FitDiagnostics jobs per directory, 792 globally unique toy seeds, and matching
toy/FitDiagnostics seeds. All 12 productions are complete. Each year-channel
summary contains 594 canonical FitDiagnostics files and 594,000 toy rows.

The final maximum absolute fixed-model median pulls are:

| Year-channel | Inclusive | Clean | M250 inclusive |
|---|---:|---:|---:|
| 2017e | 0.283 | 0.284 | 0.188 |
| 2017m | 0.352 | 0.352 | 0.176 |
| 2018e | 0.358 | 0.358 | 0.193 |
| 2018m | 0.442 | 0.442 | 0.305 |

All four year-channel combinations pass `|median pull| < 0.5`. The global worst row is 2018m,
VV truth, 2-sigma injection, M2500, fixed Dijet at `-0.4416`; its bootstrap
95% interval does not reach `-0.5`. Across all fixed fits, 8,469/1,584,000
rows (0.535%) have bad encoded status and eight rows have invalid asymmetric
uncertainties. The largest single-file bad-status fraction remains the
low-mass Dijet-truth 0s fixed-VV fit, reaching 5.3% in 2018e. Final reports are
`bias_report_{17e,17m,18e,18m}_t1k/`.

After completion, report fixed-model inclusive and clean median pulls together
with encoded bad-status and invalid-`rErr` fractions. Treat Envelope results as
secondary. A final pass requires `|median pull| < 0.5` on the complete mass grid;
call out any result whose uncertainty still makes the threshold decision
ambiguous. Do not merge focused reruns into the primary 1000-toy result unless
they were generated from the same frozen configuration and their replacement
rule was defined before inspecting the result.

### M250 Dijet-Truth 0s VV Failure Diagnosis

The 22/300 bad-status rows in the 250-GeV 0s Dijet-truth to fixed-VV fit are
not resolved by opening the signal-strength range below zero. A focused
20-toy strategy-0 test with `rMin=-2` reduced the encoded bad-status count from
2/20 to 1/20, but 9/20 fits then landed at the new `r=-2` boundary, the median
pull moved from approximately zero to `-1.407`, and the log contained 137
negative-event or NaN warnings. The two nominally recovered canonical failures
both moved to `r` approximately `-2`; this is not a valid recovery.

For this 250-GeV 0s study, retain `rMin=0` and strategy 0. Do not use
`rMin=-2` as a production prescription or launch the corresponding 300-toy
variant. This analysis-specific result overrides the generic low-mass
`rMin=-2` example in the bias-study skill. Do not add a mass-specific fit
treatment unless representative boundary and interior failures first show a
common, physically valid cause in likelihood-profile and VV-parameter checks.

The preserved exploratory tools and comparison output are:

```bash
ws_18e_dj_ortho_250-6000_t300_seed654321_s0/run_diagnose_m250_0s_vv_rminm2.sh
ws_18e_dj_ortho_250-6000_t300_seed654321_s0/summarize_m250_0s_vv_diagnostic.py
ws_18e_dj_ortho_250-6000_t300_seed654321_s0/diagnostics/m250_djtruth_0s_vv_status_comparison.csv
```

The next focused diagnostic is to keep the production configuration unchanged,
classify the 22 failures by boundary/interior location and encoded status, and
run likelihood profiles for a small representative subset. Final reporting
must retain the bad-status fraction and compare inclusive versus clean medians.

### Other-Channel 100-Toy Validation

This section records the historical 100-toy screening step. Use the later
300-toy closure reports and focused 2018-muon confirmations for current
decisions; do not quote the 100-toy maxima as the final four-combination result.

The 2017 electron, 2017 muon, and 2018 muon orthogonal-Dijet validations are
complete for all three truth models. Each of the nine setup directories has 22
workspaces, 66 toy outputs, 198 canonical FitDiagnostics outputs, and six
additional stage-diagnostic outputs. The independent toy seeds are `654322`,
`654323`, and `654324`, respectively.

The maximum absolute fixed-model median pulls, comparing both inclusive and
clean samples, are 0.396 for 2017 electron, 0.473 for 2017 muon, and 0.504 for
2018 muon. The first two channels pass the strict `< 0.5` criterion. The 2018
muon result is a marginal failure at Dijet truth, 2-sigma injection, M500,
fixed Atlas. Do not label that channel closed or tune global fit bounds from
this single point; inspect the affected and nearby masses with the unchanged
production settings at 0-, 1-, and 2-sigma injections first.

The helper `prepare_other_channels_100toy.sh` reproduces these setups. Generated
`ws_*` setup directories and `bias_report_*` reports remain untracked outputs.

Default 2018 electron dimensionless background seeds:

```bash
seed_tables/2018e_dimensionless_background_seeds.tsv
```

Seed table format:

```text
<mass> <model> <p0> <p1> <p2>
```

For `atlas` seed checks:

```bash
rg -n " atlas " seed_tables/2018e_dimensionless_background_seeds.tsv
```

Generated setup directories are reproducible outputs and should generally not
be committed:

```bash
workspaces_*/
plots/
limit/outputs/
```

`run_mass4000_test.sh` generated by `make_bias_setup.py` accepts a mass argument
despite its name:

```bash
./run_mass4000_test.sh <mass> <expectSignal>
```

Use this for quick affected-mass checks before full grid reruns.

## PAG Presentation Result Packaging

- Build a dated, self-contained export directory such as
  `presentation_export_YYYYMMDD/`. Copy presentation assets into it; do not
  overwrite canonical analysis outputs merely to change labels or layout.
- Use only the currently validated final sources: the four 1000-toy bias
  reports, `AN_260710rangefix_final` signal fits,
  `AN_260710_scale_shift_final_v3` scale fits, v5 blind expected limits, and
  validated impact results. Failed or diagnostic impact directories must be
  identified as diagnostics and must not appear as final results.
- For bias closure, prefer the existing ROOT-based median-pull plots over a
  stylistically recreated Python version. Fixed Dijet/VV/Atlas fits are the
  primary result and Envelope is secondary. The slide or accompanying table
  must state inclusive and clean median pulls, bad encoded-status fraction,
  invalid-uncertainty fraction, toy count, seed mode, mass range, and the
  `|median pull| < 0.5` criterion.
- When explaining the final dimensionless background implementation, define
  `x = m_llgamma / (13 TeV)` (`m_llgamma / 13000` when masses are in GeV) and
  describe the Dijet/VV/Atlas formulas as being
  evaluated with dimensionless logarithms and finite, conditioned parameter
  ranges. The final Orthogonal-Dijet form re-pivots the Dijet logarithm at
  18 GeV to reduce parameter correlation; this is a coordinate
  reparameterization, not a mass-local correction.
- Distinguish numerical reparameterization from model selection. Rewriting the
  raw powers with dimensionless `x` and exponential log-polynomials is the
  numerically stable implementation of the intended shape family. Fixing the
  VV/Atlas endpoint powers to 10 and choosing order 2 are frozen background-
  basis choices validated by the toy studies; do not present those choices as
  consequences of making the variable dimensionless.
- For PAG slides, do not use the unexplained internal shorthand `safe form`.
  Prefer: "Background functions are implemented in a dimensionless,
  numerically stable parameterization." State that the same frozen form is
  applied to every mass, year-channel, truth model, and 0s/1s/2s injection.
  Make clear that no isolated mass point receives a special production
  treatment. Put the detailed formulas and parameter bounds in backup slides.
- Any change to the dimensionless basis, pivot, endpoint constraint, order,
  seed table, or parameter bounds requires fresh setup directories. Revalidate
  the common configuration before using it in presentation results; do not
  infer validity from algebraic equivalence alone.
- In a final bias presentation export, use this flat channel layout:
  `03_bias_closure/{17e,17m,18e,18m}/{dijet,vv,atlas}/`. Each channel directory
  contains only its nine final 1000-toy ROOT median-pull plots for 0s/1s/2s.
  Put `ROOT_QUICKLOOK_4CH_FINAL1000_2S.png` and
  `summary_4channel_final.csv` directly under `03_bias_closure/`; keep QA plots
  under `qa_matplotlib/`. Do not add intermediate `root_based/`,
  `root_final_1000/`, or per-channel report-CSV layers.
- When refreshing the final bias export, replace the presentation copies in the
  four channel directories with the current final 1000-toy ROOT plots. Exclude
  legacy, 100-toy, 300-toy, focused 600-toy, and old-versus-new plot copies from
  the final package. This cleanup applies only to the presentation export; do
  not delete canonical workspaces, reports, or audit sources.
- Apply CMS labels consistently:
  - use `CMS Simulation` for signal-model and other MC-only plots;
  - use `CMS Work in progress` for data fits, bias pseudo-experiments, blind
    expected limits, and impacts;
  - do not use `CMS Preliminary` unless the result has received the required
    approval for that label.
- With current `mplhep`, `mh.cms.label(data=False)` already supplies the
  `Simulation` qualifier. Do not also pass `label="Simulation"`; that renders
  `CMS Simulation Simulation`. Inspect the exported PNG/PDF and require exactly
  one CMS status qualifier before packaging or placing the plot on a slide.
- Use CMS-like styling for newly produced Python figures, preferably
  `mplhep.style.use("CMS")`. Keep luminosity and collision energy in the usual
  top-right position. Do not put internal source paths or audit footnotes
  inside the plotting area; record provenance in `SOURCE_NOTES.md` instead.
- Expected-limit slides must identify the result as blind expected. Do not
  report an observed limit while data remain blinded. Scale-variation plots must state
  that variations are evaluated relative to the final nominal signal model.
- Present systematics in two slides when space permits. First show the
  documented 2017--2018 uncertainty inventory (AN Table 12). Then show the
  direct final-v5-workspace `theta = 0, +/-1` response for `egm_scale_<year>`
  and `muo_scale_<year>`. Treat the fitted-mean scan as derivation evidence and
  the workspace response as implementation evidence. State that resolution
  terms are signal-yield `lnN` nuisances, not width morphing.
- A frozen packaged export should contain `README.md`, `COPY_TO_LOCAL.md`,
  `SLIDE_OUTLINE_KO.md`, `SOURCE_NOTES.md`, `PLOT_LABEL_POLICY.md`, a quicklook,
  a sorted `FILE_INDEX.txt`, and `SHA256SUMS`. Rebuild composite quicklooks
  after relabeling their source panels so old embedded labels do not survive.
- Use `rsync` of the export directory as the default handoff path. For ordinary
  presentation edits, update and validate the directory only; do not rebuild
  the sibling tarball or regenerate the full checksum manifest on every edit.
  Rebuild `FILE_INDEX.txt`, `SHA256SUMS`, and the tar archive only when the user
  explicitly requests a frozen archive or final packaged handoff. At that time,
  validate PNG/PDF counts, run `sha256sum -c SHA256SUMS`, inspect the archive
  listing, and report its size and SHA-256 digest. Keep presentation exports
  and archives untracked unless the user explicitly requests a commit.

## Safety And Style

- Prefer `rg`/`rg --files` for discovery.
- Keep edits narrowly scoped to the requested analysis workflow.
- Use `apply_patch` for manual file edits.
- Do not set up or run persistent resident processes, remote-control sessions,
  remote task dispatch, automatic reconnection loops, scheduled execution, or
  background agents unless the user explicitly changes this instruction.
- Do not delete tracked analysis outputs, macros, or style files unless the user
  explicitly asks.
- Do not commit generated ROOT/ACLiC products (`*.root`, `*_C.so`, `*_C.d`,
  `*_rdict.pcm`) unless explicitly requested.
- If sandboxed Git writes fail on `.git/index.lock`, rerun the necessary Git
  command with escalation instead of changing repository contents.
