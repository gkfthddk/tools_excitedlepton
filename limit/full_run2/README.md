# Full Run 2 statistical-combination preparation

The current final statistical model covers 2017+2018 only (101.2 fb^-1).
This directory contains the input templates for adding the published 2016
result. Recovered legacy counting cards have now been located under the
external `bokim_Combined` area through 5000 GeV. Their event counts and rates
agree, after the published rounding, with the final JHEP tables, and their
24-point `AsymptoticLimits` reproduction agrees with the vector-digitized
AN-2017/338 v15 asymptotic curves within 5.254%. Three card nuisance values do
not agree with the final publication table, so the statistical-model review
remains open. This directory therefore still does **not** contain an
authoritative 2016 card, a Full Run 2 limit, or an observed Full Run 2 result.

When the 35.9 fb^-1 2016 model is validly combined with the current 101.2
fb^-1 model, the expected-only Full Run 2 label is 137.1 fb^-1.

Do not combine a digitized 2016 limit curve with the v5 limit curve. A valid
Full Run 2 result requires the published 2016 datacard (or an equivalent,
fully documented statistical model), including its signal normalization and
nuisances at every mass to be combined.

## Required decisions

1. Recover the authoritative 2016 cards and record their provenance.
2. Check every card into the manifest with its exact SHA-256 digest and mark it
   `validated` only after the statistical-model content has been reviewed.
3. Classify every 2016 nuisance in the policy TSV as `correlated`, a
   same-name `uncorrelated` collision, or an explicitly 2016-only `independent`
   source. Missing classifications are rejected.
4. Apply the reviewed three-parameter luminosity split below. The preparation
   tool requires and replaces the existing luminosity rows; it does not add
   the new terms on top of the old totals.
5. Confirm process definitions, signal cross-section convention, branching
   fraction, mass points, and the treatment of the counting model versus the
   unbinned 2017+2018 shape model.

## 2016 reproduction audit

The reproducible reference inputs are:

```text
2016_publication_card_reference.csv
2016_publication_nuisance_reference.csv
2016_limit_curve_reference.csv
```

The curve CSV records values recovered from the vector paths in AN-2017/338
v15 Figure 19 and the final publication Figure 6. The former is the historical
asymptotic comparison; the latter used full CLs and is not an interchangeable
AsymptoticLimits reference.

Run the 24-point local asymptotic reproduction with:

```bash
limit/run_2016_only_reproduction.sh \
  --output-dir ~/tmp/llgm_2016_reproduction
```

Validate it in the `llgm` Python environment with:

```bash
python limit/validate_2016_reproduction.py \
  --results-base ~/tmp/llgm_2016_reproduction
```

The current audit has 24 finite ROOT outputs with ordered expected quantiles,
zero rounded event-count/rate mismatches against the final publication, and a
maximum absolute AN v15 curve difference of 5.254%. The remaining publication
Table 1 discrepancies are:

| channel | card nuisance | card | publication |
|---|---|---:|---:|
| `eeg` | `lep_sf_eeg` | 1.0% | 2.5% |
| `eeg` | `pho_sf` | 1.0% | 1.5% |
| `mmg` | `pho_sf` | 1.0% | 1.5% |

Do not silently edit the recovered cards to close these differences. First
recover the final card-production explanation or an authoritative statistical
model. Exact reproduction of the final publication curve is a separate
full-CLs task. Before launching that longer calculation, recover its toy/grid
configuration, validate `eeg250` and `mmg1000` as staged Condor jobs, and only
then expand to the remaining mass points.

## Provisional workflow-test policy

The analysis team authorized a temporary policy for restoring and testing the
Full Run 2 workflow before the final nuisance-correlation review is complete.
It uses the recovered 2016 card values without editing the three publication
table discrepancies, applies the reviewed three-component luminosity split,
and keeps every other recovered 2016 nuisance independent of the 2017+2018
model. These inputs and outputs are not physics results.

The tracked workflow-test inputs are:

```text
manifest_2016.provisional.tsv
correlations.provisional_workflow_test.tsv
```

The preparer accepts them only with `--allow-provisional-workflow-test`. In
that mode it requires `verification_status=provisional`, requires the output
directory name to contain `workflow_test`, adds a non-physics banner to every
card, and records `physics_use=forbidden` in `PREPARATION_METADATA.json`. The
ordinary mode continues to require `verification_status=validated`.

Run the audit and prepare the 24 common-grid cards with:

```bash
python3 limit/prepare_full_run2_combination.py \
  --manifest limit/full_run2/manifest_2016.provisional.tsv \
  --correlations limit/full_run2/correlations.provisional_workflow_test.tsv \
  --allow-mass-subset \
  --allow-provisional-workflow-test \
  --audit-only

python3 limit/prepare_full_run2_combination.py \
  --manifest limit/full_run2/manifest_2016.provisional.tsv \
  --correlations limit/full_run2/correlations.provisional_workflow_test.tsv \
  --allow-mass-subset \
  --allow-provisional-workflow-test \
  --output-dir \
  limit/AN260710_limit_20260710/combined_fullrun2_workflow_test_v1
```

On 2026-08-26, the audit passed for all 24 provisional cards and the preparer
created 12 `eeg` plus 12 `mmg` cards. Representative `text2workspace.py`
conversion passed for `eeg250` and `mmg1000`. The blind expected
`AsymptoticLimits` test completed for `eeg250` with ordered expected quantiles
`0.4975, 0.6764, 0.9648, 1.3610, 1.8402`. The local `mmg1000` fit was stopped
after about five minutes and moved to a single staged Condor job. Cluster
`9209689.0` terminated normally with exit code 0 after 18 minutes 59 seconds.
Its ROOT output contains five finite, strictly ordered expected quantiles
`0.0199, 0.0322, 0.0542, 0.0905, 0.1422`, and its logs contain none of the
configured fit-failure signatures. These are successful workflow tests, not
physics results.

The 24-job Condor manifest can be regenerated without submission using:

```bash
limit/submit_combine_limits_condor.sh \
  --input-base \
  limit/AN260710_limit_20260710/combined_fullrun2_workflow_test_v1 \
  --output-base \
  limit/AN260710_limit_20260710/outputs_fullrun2_workflow_test_v1 \
  --batch-name llgm_limits_fullrun2_workflow_test_v1 \
  --dry-run
```

The production manifest contains exactly 24 rows, split as 12 `eeg` and 12
`mmg`. The submitter also supports `--channel` and the exact-mass filter
`--mass N`. A single `mmg1000` representative job was
completed as Condor cluster `9209689` under
`outputs_fullrun2_workflow_test_v1_stage_mmg1000/`. The representative
electron and muon workflow tests passed before the 24-point provisional scan
was submitted.

### Mass-dependent provisional plot through 6000 GeV

The mass-dependent workflow-test plot uses the provisional 2016+2017+2018
results at the 12 masses for which recovered 2016 cards exist:

```text
250, 500, 750, 1000, 1250, 2000, 2500, 3000, 3500,
4000, 4500, 5000 GeV
```

It then uses the validated 2017+2018 v5 expected results at 5500 and 6000 GeV.
Those two high-mass points do not include 2016. The plotting code keeps the
bands and median line visually continuous between 5000 and 5500 GeV, marks
the dataset transition at their midpoint, and writes a JSON containing the
source label, ROOT path, SHA-256 digest, and five expected quantiles for every
plotted mass. The continuous segment is a presentation choice and does not
change the recorded dataset assignment. The code rejects missing, non-finite,
or non-ordered expected quantiles.

The completed provisional scan can be reproduced with:

```bash
limit/submit_combine_limits_condor.sh \
  --input-base \
  limit/AN260710_limit_20260710/combined_fullrun2_workflow_test_v1 \
  --output-base \
  limit/AN260710_limit_20260710/outputs_fullrun2_workflow_test_v1 \
  --batch-name llgm_limits_fullrun2_workflow_test_v1
```

The production completed with 12 ROOT results and 12 Combine logs in each of
`eeg/` and `mmg/`. All 24 ROOT files contain five finite, strictly ordered
expected quantiles. No production or Condor log contains a configured
fit-failure, nonzero-exit, or hold signature. Make the two plots with:

```bash
limit/draw_full_run2_workflow_test_limits.sh
```

The generated, untracked workflow-test artifacts are:

```text
limit/AN260710_limit_20260710/plots_fullrun2_workflow_test_v1/
  expected_limits_mixed_lumi_eeg.png
  expected_limits_mixed_lumi_mmg.png
  expected_limits_mixed_lumi_eeg.csv
  expected_limits_mixed_lumi_mmg.csv
  expected_limits_mixed_lumi.provenance.json
```

The plot title identifies `137.1 fb^-1` through 5000 GeV and `101.2 fb^-1` at
5500/6000 GeV. Keep `CMS Work in progress`; this provisional combination is
not a validated physics result.

The cross-section plot overlays the four tracked legacy NLO theory curves from
`limit/theory_curves_compositeness_scales.tsv`: `Lambda=M*`, 10 TeV, 15 TeV,
and 25 TeV. Their legacy gray, red, magenta, and blue colors are preserved, and
the equal-mass legend is rendered with the channel-specific excited-lepton
symbol. The table already contains the legacy k-factor-applied cross sections;
do not apply another k-factor when plotting it.

Generate the matching legacy-style compositeness-scale plots with:

```bash
limit/draw_full_run2_workflow_test_compositeness.sh
```

This writes two variants per channel. The presentation version stops at 5000
GeV, the highest mass with an actual 2016+2017+2018 combined limit, and does
not add a manual endpoint. The legacy-comparison version includes the
historical manual 6000 GeV prescription. There are no recovered legacy
coefficients at 2500, 3500, 4500, or 5500 GeV, so those masses are recorded as
skipped and are not synthesized. The 6000 GeV compositeness point in the
legacy-comparison version reuses the 5000 GeV Full Run 2 cross-section limit;
it does not invert the 2017+2018-only 6000 GeV cross-section result. CSV and
JSON sidecars record the conversion method, skipped masses, extrapolated
quantiles, and manual endpoint. These presentation figures suppress the
internal conversion note; its provenance remains in the sidecars and in the
legacy-comparison output filename.

```text
limit/AN260710_limit_20260710/plots_fullrun2_workflow_test_v1/
  compositeness_fullrun2_eeg_m5000.{csv,json,pdf,png}
  compositeness_fullrun2_mmg_m5000.{csv,json,pdf,png}
  compositeness_fullrun2_eeg_m6000_legacy_manual.{csv,json,pdf,png}
  compositeness_fullrun2_mmg_m6000_legacy_manual.{csv,json,pdf,png}
```

`prepare_full_run2_combination.py` supports channel-scoped renaming only for
`lnN` and `shape` nuisances, matching Combine's documented behavior. A
same-name `param`, `flatParam`, `discrete`, `gmN`, or other unsupported
nuisance that must be decorrelated has to be renamed in the authoritative 2016
model first, with the manifest hash updated. The policy is exhaustive: an
omitted differently named nuisance is not silently treated as independent. The
tool never guesses.

## Workflow

### 1. Inventory the recovered legacy cards

Create an immutable review manifest for the 12 common mass points per channel:

```bash
python3 limit/inventory_legacy_2016_cards.py \
  --legacy-base \
  /u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/230621_limit_updates \
  --output ~/tmp/manifest_2016_recovered.tsv
```

This checks that all 24 cards exist, records their SHA-256 digests, requires
positive signal rates and non-negative counting observations, and verifies a
consistent nuisance name/type signature in each channel. The output is marked
`verification_status=recovered`, so the combination preparer rejects it. This
is intentional. Do not change the status to `validated` until the recovered
cards have been matched to the published 2016 model and the review checklist
below is closed.

The recovered common grid is:

```text
250, 500, 750, 1000, 1250, 2000, 2500, 3000, 3500,
4000, 4500, 5000 GeV
```

There is no recovered 2016 input at 5500 or 6000 GeV. Those points remain
2017+2018-only and must not be included in a 137.1 fb^-1 curve.

### 2. Close the statistical-model review

The recovered cards use a 2016 counting model with `lstar`, `prompt`, and
`jet` processes. Before validation, document:

- the publication or analysis-note source and exact signal cross-section and
  branching-fraction convention;
- agreement of the signal normalization with the published 2016 inputs;
- the meaning and applicability of every 2016 nuisance;
- the luminosity-component decomposition needed to combine the legacy 2.5%
  total with the current 2017/2018 component split; and
- the intended cross-year treatment of PDF, pileup, lepton/photon efficiency,
  trigger, energy/momentum scale, and 2016-only background uncertainties.

In particular, `eg_scale` and `mu_scale` are 2016 yield `lnN` terms, whereas
the current v5 `egm_scale_<year>` and `muo_scale_<year>` nuisances are
parametric signal-shape mean shifts. Do not correlate them merely because the
names are similar. The legacy `lumi_cor161718` line is not an approved policy
and must not be copied.

### Luminosity correlation policy

Use the CMS luminosity Twiki recommendation supplied by the analysis team:

| nuisance | 2016 | 2017 | 2018 |
|---|---:|---:|---:|
| `lumi_13TeV_1516_I` | 1.0118 | - | - |
| `lumi_13TeV_151617_I` | 1.0004 | 1.0055 | - |
| `lumi_13TeV_15161718_I` | 1.0035 | 1.0061 | 1.0084 |

The three rows are independent nuisance parameters. Their quadrature totals
are approximately 1.231% for 2016, 0.821% for 2017, and 0.840% for 2018. The
preparer replaces `lumi` in the recovered 2016 card and replaces `lumi_2017`,
`lumi_2018`, and `lumi_cor1718` in the v5 card. It rejects missing rows or
values that differ from the reviewed inputs. Luminosity must therefore not be
listed again in the ordinary correlation-policy TSV.

### 3. Prepare reviewed cards

Copy the templates to local working files and fill them with reviewed values:

```bash
cp limit/full_run2/manifest_2016.template.tsv ~/tmp/manifest_2016.tsv
cp limit/full_run2/correlations.template.tsv ~/tmp/full_run2_correlations.tsv
sha256sum /path/to/authoritative/2016/cards/*.txt
```

Run the read-only audit first:

```bash
python3 limit/prepare_full_run2_combination.py \
  --manifest ~/tmp/manifest_2016.tsv \
  --correlations ~/tmp/full_run2_correlations.tsv \
  --allow-mass-subset \
  --audit-only
```

The default requires the 2016 cards to cover exactly the v5 mass grid. If the
published 2016 model has a smaller grid, `--allow-mass-subset` permits only
the validated intersection and records that choice in metadata; missing cards
must never be invented or interpolated.

After the audit passes, prepare cards in a new directory:

```bash
python3 limit/prepare_full_run2_combination.py \
  --manifest ~/tmp/manifest_2016.tsv \
  --correlations ~/tmp/full_run2_correlations.tsv \
  --allow-mass-subset \
  --output-dir limit/AN260710_limit_20260710/combined_fullrun2_v1
```

This command stops after creating combined text cards and
`PREPARATION_METADATA.json`. It does not run `text2workspace.py`, Combine, or
the compositeness-scale conversion. Validate representative electron and muon
cards before launching the full blind expected-limit production.

After representative-card validation, prepare (but do not submit) the 24 blind
expected-limit jobs:

```bash
limit/submit_combine_limits_condor.sh \
  --input-base limit/AN260710_limit_20260710/combined_fullrun2_v1 \
  --output-base limit/AN260710_limit_20260710/outputs_fullrun2_v1 \
  --batch-name llgm_limits_fullrun2_v1 \
  --dry-run
```

The prepared directory contains only the reviewed 250--5000 GeV intersection,
so the job manifest must contain exactly 24 rows: 12 `eeg` and 12 `mmg` jobs.
Remove `--dry-run` only after inspecting that manifest. The job runner always
uses `--run blind`; do not add observed limits to this recovery production.

Once validated expected cross-section limits exist, feed their extracted CSV
to `limit/draw_compositeness_limits.py` with the same reviewed NLO theory grid.
Keep the plot labeled expected-only and `CMS Work in progress`.
