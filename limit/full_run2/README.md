# Full Run 2 statistical-combination preparation

The current final statistical model covers 2017+2018 only (101.2 fb^-1).
This directory contains the input templates for adding the published 2016
result. Recovered legacy counting cards have now been located under the
external `bokim_Combined` area through 5000 GeV, but their publication
provenance and statistical-model interpretation are not yet validated. This
directory therefore still does **not** contain an authoritative 2016 card, a
Full Run 2 limit, or an observed result.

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
