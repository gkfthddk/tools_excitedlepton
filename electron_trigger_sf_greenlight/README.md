# Electron-trigger SF green-light validation

## Internal prescription decision

The analysis internally retains the legacy event prescription

```text
SF_event = SF_U(e1) * SF_U(e2),
```

where `U` is the `passingHLT2` unseeded-leg map. A final comparison against the
factorized seeded/unseeded event-efficiency OR was performed on all 44 selected
signal year-mass points. The maximum absolute signal-normalization differences
were 0.00840% for 2017 and 0.00706% for 2018; the maximum populated-bin
`m_eegamma` shape differences were 0.0143% and 0.00859%. All points passed the
predeclared normalization and 0.1% shape criteria, with no invalid inputs or
negative legacy-weight entries.

The numerical record is under `outputs/signal_trigger_event_or/` and can be
reproduced with `validate_signal_trigger_event_or.py`. This fixes the internal
prescription but does not constitute the external electron-trigger
scale-factor green light.

This directory reconstructs the electron-trigger scale factor on the preserved
legacy `SSBMiniTree` outputs without modifying the legacy CMSSW area.
The reader runs in the current CMSSW 14 environment because the legacy
CMSSW 10_6 PyROOT build is tied to Python 2; this does not modify the input
ROOT files or the stored analysis quantities.

The legacy skim stores:

- `Wsfl1`: event weight with the non-trigger object scale factors (and the 2017
  prefiring weight), but without the electron-trigger SF;
- `Wsf`: the product of all object scale factors, including
  `SF_HLT2(e1) * SF_HLT2(e2)`, but without the event normalization, pileup, or
  prefiring weights;
- `Wpu`: the pileup weight; and
- the two selected electrons' corrected transverse momenta and eta values.

The audit independently reads the preserved `passingHLT2/EGamma_SF2D` map,
reconstructs the two-leg event SF with the legacy 499 GeV cap, and compares

```text
W_noETrig   = Wsfl1 * Wpu
W_withETrig = W_noETrig * SF_HLT2(e1) * SF_HLT2(e2)
```

It also checks that the stored `Wsf` branch is consistent with the independently
reconstructed trigger factor.

Run the focused tests with:

```bash
./electron_trigger_sf_greenlight/run_smoke_test.sh 2017 10000
./electron_trigger_sf_greenlight/run_smoke_test.sh 2018 10000
```

Use `0` instead of `10000` to read every event in the selected skim file. The
JSON summaries are written under `electron_trigger_sf_greenlight/outputs/`.

Passing criteria for the smoke test are:

- at least one valid event;
- no missing or non-finite required inputs;
- no zero or non-finite SF-map values; and
- no stored-`Wsf` consistency failures at relative tolerance `1e-9`.

After both years pass, extend the same off/on definition to all electron-channel
background samples and build the control-region data/background comparison.

## Control-region comparison

Run the one-file-per-component workflow test with:

```bash
./electron_trigger_sf_greenlight/run_cr_comparison.sh subset
```

The subset output is a workflow test and must not be quoted as a physics
agreement result. After inspecting it, run the full preserved 2017 and 2018 CR
samples with:

```bash
./electron_trigger_sf_greenlight/run_cr_comparison.sh full
```

The full command reads all preserved skim files listed by the legacy
`Analysis_drawSR/input/tuneP_*CR*` lists. It writes CMS-style PNG/PDF plots for
the leading and subleading electron transverse momentum and eta, and for
`m_eegamma`, together with CSV and JSON agreement summaries under
`outputs/cr_full/`.

For the electron-trigger scale-factor green-light review, each comparison has
three panels:

1. the post-SF stacked background and data, with the pre-SF total background
   overlaid as a dashed line;
2. post-SF Data/MC with the MC statistical uncertainty; and
3. MC(SF on)/MC(SF off), which isolates the correction itself.

The run also writes `YEAR_event_electron_trigger_sf.{png,pdf}` with the
background-weighted event-level `SF(e1)*SF(e2)` distribution and weighted
mean. Use the leading-electron transverse-momentum comparison as the main
trigger-validation distribution and retain `m_eegamma` as the analysis-variable
cross-check.

The mini trees do not contain the complete set of background systematic
variations. The band produced here is therefore labeled `MC stat.` and must not
be described as a total background uncertainty. A total-uncertainty comparison
requires separately validated systematic-variation inputs.

## Two-figure review summary

After the full CR run is complete, compose the two slide-ready review figures:

```bash
cd electron_trigger_sf_greenlight
python3 make_review_summary.py
```

This writes PNG and PDF versions under `outputs/review_summary/`:

- `01_event_sf_2017_2018` explains the direction and magnitude of the applied
  correction; and
- `02_leading_electron_pt_2017_2018` shows the post-SF Data/MC comparison and
  the isolated MC(SF on)/MC(SF off) response.
