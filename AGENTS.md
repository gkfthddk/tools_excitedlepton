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

The current AN and limit production cover 2017+2018 data only, with
`101.2 fb^-1`. A published 2016 counting result exists, but its authoritative
statistical inputs are not available in the current workspace. Do not append a
2016 card blindly. First recover and validate the published 2016 datacard or
equivalent statistical model, then define the cross-year nuisance correlations
and check compatibility with the 2017+2018 shape model. If those authoritative
inputs are recovered, this is a statistical-combination task rather than a
reason to redo the published 2016 analysis; it is still not just an unchecked
`combineCards.py` invocation.

## External Reviews And Documentation

Keep analysis-production status separate from external approval and document
closure. The current remaining items are:

- obtain the electron-trigger review green light and answer the question about
  the post-scale-factor data/background agreement;
- complete the CMS Statistics Committee review questionnaire;
- confirm the ANv3 comment status with the previous analysis team and close any
  unresolved comments;
- validate the prepared 1000-toy production for all four year-channel
  combinations before calling it complete;
- document the provenance of the existing muon-trigger assignments and the
  legacy 5500/6000 GeV systematic inputs;
- regenerate and validate multiple-Lambda curves, the `m* = Lambda` benchmark,
  and compositeness-scale limits;
- update the existing AN and paper drafts with the recovered analysis; and
- complete a representative `mmg` nuisance-impact validation.

## Analysis Reporting Terminology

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

The prepared final configuration is four channels times three truth models,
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
toy/FitDiagnostics seeds. These directories are prepared but are not validated
until every DAG has finished and all expected outputs pass checks.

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
