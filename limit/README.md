# Final limit workflow

This directory contains the Run-2 excited lepton final-limit helper scripts.

## Environment

Use the Combine/ROOT environment for datacards and limits:

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd tools/limit
```

Use the `llgm` Python environment for plotting:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm
```

## Object SF And L1 Validation

Recompute the mass-dependent object-SF and L1-prefiring yield shifts from the
legacy ROOT files and compare their maxima with the normalization nuisances in
`make_datacards_eeg_1718.sh`:

```bash
python3 recompute_object_sf_l1.py
python3 recompute_muon_sf.py
```

The command is independent of the current signal-fit production and writes:

```text
systematics_validation/object_sf_l1_masspoints.tsv
systematics_validation/object_sf_l1_validation.tsv
systematics_validation/muon_sf_payload_bins.tsv
systematics_validation/muon_sf_validation.tsv
systematics_validation/README.md
```

The first table contains every histogram integral and relative shift. The
second applies the documented maximum-variation reduction and reports
`match`, `close`, or `mismatch` against the current datacard value. L1 uses the
larger absolute shift from both `l1u_Mllg` and `l1d_Mllg`. The final photon-ID
values are directly reproduced from `Analysis_SigSelEffforAll/output`; do not
substitute the distinct `_PhoIDsyst/output` ROOT set. The remaining mismatches
are the muon trigger provenance gap and the conservative muon ID+ISO values.
The muon-specific tables separate the custom tuneP trigger payload from the
standard POG cross-check: ID+ISO is bounded by the 1% card assignment, while the
preserved custom-TnP signal variation does not yet reproduce the 0.5%/0.4%
trigger constants.
The full methodology and interpretation are recorded in
[`systematics_validation/README.md`](systematics_validation/README.md).

Resolution-yield cross-checks are produced separately from the shifted-fit
mean calculation:

```bash
python recompute_resolution_yields.py
```

This writes `systematics_validation/resolution_yield_masspoints.tsv` and
`systematics_validation/resolution_yield_summary.tsv`. The available legacy
shifted branches/histograms were filled after nominal event selection, so this
calculation measures migration through the stored `0 < Mllg < 20000 GeV`
range. It does not reproduce a full shifted-selection acceptance calculation.
Do not replace the AN Table 12 yield assignments with these migration numbers
without an independent selection-level source.

The completed scan contains 264 up/down rows with no missing or invalid input.
EGM migration is exactly zero for all channel/year/mass points. The largest
muon migration is `9.66e-8` in 2017 and `1.90e-7` in 2018, consistent with
floating-point histogram summation. These results confirm integral
preservation; they do not establish a zero resolution acceptance uncertainty.

## Flow

1. Build shape-nuisance workspaces:

```bash
python prepare_signal_shape_systematics.py \
  --signalfit-dir ../sigfit/AN_260710_scale_shift_final_v3 \
  --nominal-dir ../sigfit/AN_260710_sigfit_final/fit_results \
  --resolution-yield-table resolution_yield_lnN_AN_table12.tsv \
  --output AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv

./make_shape_workspaces_1718.sh \
  --channel eeg \
  --shape-syst AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv \
  --sigfit-2017 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg17EstarfitResult.txt \
  --sigfit-2018 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt \
  --output-2017 AN260710_limit_20260710/shape_workspaces_v4/2017e \
  --output-2018 AN260710_limit_20260710/shape_workspaces_v4/2018e
```

For the muon channel, use the same v4 table with the final `Mustar` fits and
fresh `2017m`/`2018m` output directories:

```bash
./make_shape_workspaces_1718.sh \
  --channel mmg \
  --shape-syst AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv \
  --sigfit-2017 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg17MustarfitResult.txt \
  --sigfit-2018 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18MustarfitResult.txt \
  --output-2017 AN260710_limit_20260710/shape_workspaces_v4/2017m \
  --output-2018 AN260710_limit_20260710/shape_workspaces_v4/2018m
```

The workspace generation is complete only when all four directories contain
22 ROOT files:

```bash
for d in 2017e 2018e 2017m 2018m; do
  printf '%s: ' "$d"
  find "AN260710_limit_20260710/shape_workspaces_v4/$d" \
    -maxdepth 1 -name '*.root' | wc -l
done
```

The v4 shape-workspace validation is complete: all four year-channel
combinations contain 22 ROOT files with the required nuisance content. The v5
background-decorrelated workspaces, per-year cards, combined cards, and blind
expected-limit outputs are also complete. Re-run the count and nuisance checks
after any future signal-fit or systematic-table change before rebuilding
datacards.

2. Build per-year datacards:

```bash
./make_datacards_eeg_1718.sh \
  --channel eeg \
  --out-dir cards/eeg \
  --ws-2017 AN260710_limit_20260710/shape_workspaces_v4/2017e \
  --ws-2018 AN260710_limit_20260710/shape_workspaces_v4/2018e \
  --signal-shape-syst AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv \
  --min-mass 250 \
  --max-mass 6000 \
  --step 250
```

The script writes `y2017eeg_<mass>.txt` and `y2018eeg_<mass>.txt`.
Use `--channel mmg --out-dir cards/mmg` with
`--ws-2017 AN260710_limit_20260710/shape_workspaces_v4/2017m` and
`--ws-2018 AN260710_limit_20260710/shape_workspaces_v4/2018m` for the muon
channel.

3. Combine 2017 and 2018 datacards:

```bash
./make_combine_cards_1718.sh \
  --channel eeg \
  --input-dir cards/eeg \
  --output-dir combined/eeg
```

The script writes `combine_eeg_<mass>.txt`.
Use `--channel mmg --input-dir cards/mmg --output-dir combined/mmg` for the
muon channel.

4. Run Combine asymptotic limits:

```bash
./run_combine_limits.sh \
  --channel eeg \
  --input-dir combined/eeg \
  --output-dir outputs/eeg \
  --robust-minimizer
```

For a command preview without running Combine:

```bash
./run_combine_limits.sh \
  --channel eeg \
  --input-dir combined/eeg \
  --output-dir outputs/eeg \
  --robust-minimizer \
  --dry-run
```

`--robust-minimizer` enables a pre-scan, pre-fit, strategy-0 Migrad, Simplex
fallback, and `MINIMIZER_freezeDisassociatedParams`. Each mass writes a log
under `OUTPUT_DIR/logs`; the runner stops if Combine reports a minimization
failure instead of accepting a potentially invalid ROOT result.

Extract the expected-limit table:

```bash
python extract_expected_limits.py \
  --channel eeg \
  --input-dir outputs/eeg \
  --output-csv tables/expected_limits_eeg.csv \
  --output-md tables/expected_limits_eeg.md
```

5. Run nuisance impact plots for representative mass points:

```bash
./run_impacts.sh \
  --channel eeg \
  --mass 3000 \
  --card-dir combined/eeg \
  --output-dir impacts/eeg \
  --parallel 8

./run_impacts.sh \
  --channel mmg \
  --mass 3000 \
  --card-dir combined/mmg \
  --output-dir impacts/mmg \
  --parallel 8
```

By default, the impact runner profiles the free background-shape parameters
and background normalizations but excludes them from the one-parameter impact
scans. These `flatParam` parameters do not have a Gaussian one-sigma interval,
so scanning them as standard nuisances can fail with `Closed range without
finding crossing`. Pass `--include-background-flatparams` only for a dedicated
diagnostic, not for the standard systematic-impact plot.

The default impact dataset is a signal-plus-background Asimov sample with
`--expectSignal 1`. This remains blind and gives meaningful impacts for signal
efficiency and shape systematics. A background-only Asimov sample can be
requested with `--expect-signal 0`, but at `r = 0` multiplicative signal
systematics have nearly zero impact and that plot must not be used as the
standard systematic ranking. The default POI range is `r = 0--5`; opening it
to large negative signal strengths can make the low-mass unbinned likelihood
numerically invalid. The runner validates the initial MultiDimFit result before
starting the nuisance fits so a failed zero-entry ROOT file or an interval that
only returns the configured `r` boundaries cannot propagate to the JSON stage.

Impact plots use an Asimov background-only fit by default
(`--toys -1 --expect-signal 0`). Run only representative mass points unless a
full scan is explicitly needed.

The script opens the POI range to `--r-range -5,5` and uses
`MINIMIZER_freezeDisassociatedParams` by default. This avoids initial-fit
failures when the background-only Asimov fit sits at the physical `r=0`
boundary.

For a command preview without running the fits:

```bash
./run_impacts.sh \
  --channel eeg \
  --mass 3000 \
  --card-dir combined/eeg \
  --output-dir impacts/eeg \
  --dry-run
```

6. Draw final limit plots:

```bash
python make_theory_xsec.py

python draw_limits.py \
  --channels eeg \
  --input-dir-eeg outputs/eeg \
  --output plots/limit_plot.png \
  --include-theory \
  --theory-table theory_xsec_lambda10.tsv \
  --y-min 5e-3 \
  --y-max 1e1 \
  --title "101.2 fb$^{-1}$ (13 TeV)"
```

With both channels:

```bash
python draw_limits.py \
  --channels eeg,mmg \
  --input-dir-eeg outputs/eeg \
  --input-dir-mmg outputs/mmg \
  --output plots/limit_plot.png \
  --include-theory \
  --theory-table theory_xsec_lambda10.tsv \
  --y-min 5e-3 \
  --y-max 1e1 \
  --title "101.2 fb$^{-1}$ (13 TeV)"
```

## Theory Curves

For the current 2017+2018 result, use the external theory table produced from
the repository LO cross-section and NLO k-factor constants:

```bash
python make_theory_xsec.py
```

This writes:

```bash
theory_xsec_lambda10.tsv
plots/theory_xsec_lambda10.png
```

The table uses the `Lambda10` benchmark and computes:

```text
sigma_NLO_fb = sigma_LO_pb * 1000 * kfactor
```

For the recovered multiple-Lambda source grid, use:

```bash
python extract_compositeness_theory_grid.py --check
```

The tracked normalized output is:

```text
theory_grid_compositeness_230626_nlo.csv
```

It preserves the cached LO averages from the ignored local
`../Cross-section_230626.xlsx` workbook and applies the retained mass-dependent
NLO k-factor exactly once. The CSV includes source-cell and average-audit
columns. It contains 149 recovered rows at 11 masses, of which 142 satisfy
`Lambda >= M*`; it is therefore a partial diagnostic source, not a complete
22-mass final compositeness grid. See `COMPOSITENESS_LIMITS.md` for plotting
requirements and provenance details.

For a legacy-style diagnostic that retains bracketed results in the hatched
`Lambda < M*` region, pass `--include-lambda-below-mass` together with
`--allow-partial`. The option does not extrapolate or create missing masses.

To reproduce the legacy workbook's power-law conversion at its 11 supported
masses through 5000 GeV, use `--conversion-mode legacy-power --allow-partial`.
This explicit audit mode reads `legacy_compositeness_power_fits_230626.csv`,
records out-of-fit-range quantiles as extrapolations, and labels the plot. It
does not create 5500 or 6000 GeV points.

Add the exact legacy 230719 hardcoded 6000 GeV endpoint with
`--include-legacy-manual-6000`. The point is read from
`legacy_compositeness_manual_points_230719.csv`, explicitly records that its
cross-section-limit source mass is 5000 GeV, and does not add a 5500 GeV point.
Compositeness plots start the x-axis at 250 GeV by default.

The cross-section constants live in:

```bash
../utils/datacard_builder.py
```

The analysis decision is to retain the existing published NLO k-factor because
no updated k-factor calculation is introduced. The repository table implements
that unchanged input. Record the original publication or analysis-note
citation in the AN and paper; do not replace the k-factor based only on the lack
of a new response from the original author.

Without `--theory-table`, `draw_limits.py --include-theory` falls back to
hardcoded legacy theory cross-section arrays stored inside `draw_limits.py`.

The arrays were copied from the legacy script:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/draw_limits.py
```

That legacy script labels the source as `DrawLimits_noObs` macros. The original
macro/table, generator setup, PDF choice, and LO/NLO bookkeeping are not fully
tracked in this repository, so preserve the published citation and the current
constants together when updating documentation.

Current usage:

- units are fb, matching the plot y-axis;
- `--theory-set 230621` is the default because it was the imported legacy
  workflow default;
- the curves implement the retained published NLO input and are not a new
  theory calculation by this analysis.

## Inputs

`make_datacards_eeg_1718.sh` reads the local copied signal-efficiency tables by
default:

```bash
sigseleff2017e_pdfsyst.txt
sigseleff2018e_pdfsyst.txt
sigseleff2017m_pdfsyst.txt
sigseleff2018m_pdfsyst.txt
```

These tables were copied from:

```bash
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/MakeInputFiles
```

The 5500 and 6000 GeV `rate`/`pdf` columns were filled from the corresponding
`bias-shapes-Mllg-{5500,6000}.txt` cards under:

```bash
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/{2017e,2018e,2017m,2018m}
```

For those same 5500 and 6000 GeV rows, the three signal-efficiency bookkeeping
columns before `rate` are `pu_Mllg` integral, `h_puden` integral, and their
ratio from:

```bash
/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/Analysis_SigSelEffforAll/output/pu230315_tuneP_Official{2017,2018}UL{E,Mu}star_m{5500,6000}.root
```

Workspace defaults point to the PNFS 230621 limit-update directories. Override
inputs with script options or environment variables:

```bash
LLGM_SIGEFF_2017E=/path/to/sigseleff2017e_pdfsyst.txt
LLGM_SIGEFF_2018E=/path/to/sigseleff2018e_pdfsyst.txt
LLGM_LIMIT_WS_2017E=/path/to/2017e/workspaces
LLGM_LIMIT_WS_2018E=/path/to/2018e/workspaces
LLGM_LIMIT_INPUT_DIR_EEG=/path/to/eeg/limit/roots
LLGM_LIMIT_INPUT_DIR_MMG=/path/to/mmg/limit/roots
```

## Signal Shape Systematics

For the current nuisance names, values, and local source/provenance paths, see
[`systematics_sources.md`](systematics_sources.md).

Build the signal systematic table from shifted SignalFit outputs:

```bash
python prepare_signal_shape_systematics.py \
  --signalfit-dir ../sigfit/AN_260710_scale_shift_final_v3 \
  --nominal-dir ../sigfit/AN_260710_sigfit_final/fit_results \
  --resolution-yield-table resolution_yield_lnN_AN_table12.tsv \
  --output AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv
```

This writes:

```bash
AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv
```

The scale columns are signed up/down relative shifts of the fitted signal mean.
They are used to build asymmetric parametric shape nuisances in the signal
workspace:

```text
egm_scale_<year>  param  0  1
muo_scale_<year>  param  0  1
```

The resolution columns are separate log-normal yield nuisances read from
`resolution_yield_lnN_AN_table12.tsv`. They use `1.01` for EGM resolution in
`eeg`, and the conservative `1.001` boundary for the effects reported as
`<0.1%` in `mmg`. Shifted-fit mean changes are not used as yield effects.

```text
egm_res_<year>  lnN
muo_res_<year>  lnN
```

Create shape-nuisance workspaces from the nominal PNFS workspaces before making
datacards:

```bash
./make_shape_workspaces_1718.sh \
  --channel eeg \
  --shape-syst AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv \
  --sigfit-2017 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg17EstarfitResult.txt \
  --sigfit-2018 ../sigfit/AN_260710_sigfit_final/fit_results/AN_260710rangefix_finalmllg18EstarfitResult.txt \
  --output-2017 AN260710_limit_20260710/shape_workspaces_v4/2017e \
  --output-2018 AN260710_limit_20260710/shape_workspaces_v4/2018e
```

For `mmg`, replace the two `Estar` fit-result paths with the corresponding
`Mustar` files and write to fresh
`AN260710_limit_20260710/shape_workspaces_v4/{2017m,2018m}` directories. The
script rewrites only the signal pdf; the background multipdf and data are
copied from the nominal workspaces.

`make_datacards_eeg_1718.sh` uses `signal_shape_systematics.tsv` by default
when it exists. In that mode the old mass-dependent `sig_mean_<year>` lnN line is
not written, avoiding double counting between scale shape and resolution lnN
effects. The `--no-signal-shape-syst` option disables this and falls back to the
older `signal_mean_lnN.tsv` or legacy fixed `eg_scale_<year>` line.

`make_combine_cards_1718.sh --rewrite-workspaces` preserves the legacy
relative workspace path rewrite, but it is off by default because absolute
workspace paths are safer for the current workflow.

### Background correlations

Background shape parameters and the discrete PDF index must be independent for
each year and channel. Build background-decorrelated copies of the final signal
workspaces before combining cards:

```bash
python decorrelate_background_workspaces.py \
  --channel eeg \
  --input-2017 AN260710_limit_20260710/shape_workspaces_v4/2017e \
  --input-2018 AN260710_limit_20260710/shape_workspaces_v4/2018e \
  --output-2017 AN260710_limit_20260710/shape_workspaces_v5/2017e \
  --output-2018 AN260710_limit_20260710/shape_workspaces_v5/2018e

python decorrelate_background_workspaces.py \
  --channel mmg \
  --input-2017 AN260710_limit_20260710/shape_workspaces_v4/2017m \
  --input-2018 AN260710_limit_20260710/shape_workspaces_v4/2018m \
  --output-2017 AN260710_limit_20260710/shape_workspaces_v5/2017m \
  --output-2018 AN260710_limit_20260710/shape_workspaces_v5/2018m
```

The resulting background variables are named, for example,
`dijet_0_2017_eeg` and `pdf_index_2018_mmg`. Generate per-year cards with the
v5 workspace paths, then combine them using:

```bash
./make_combine_cards_1718.sh \
  --channel eeg \
  --input-dir cards_v5/eeg \
  --output-dir combined_v5/eeg \
  --decorrelated-background
```

Without `--decorrelated-background`, the script retains the legacy shared
background names for compatibility and should not be used for the final
multi-year production.

Here, continuous-parameter decorrelation means replacing a common coefficient
vector in
`L_2017(theta) L_2018(theta)` with independent variables in
`L_2017(theta_2017) L_2018(theta_2018)`. It changes only parameter sharing:
the Dijet/VV/Atlas formulas, order, fit range, bounds, background normalization
treatment, data, and signal model remain unchanged. This is distinct from
`pdf_index` decorrelation. The former allows year-specific fitted shape
coefficients within a family; the latter allows year-specific RooMultiPdf
family choices. “Decorrelated” here does not mean assigning a zero Gaussian
correlation coefficient.

For the current AN260710 production, both `shape_workspaces_v4/` and the
background-decorrelated `shape_workspaces_v5/` contain 22 ROOT workspaces in
each of `2017e`, `2018e`, `2017m`, and `2018m`. The v5 card production has 44
per-year cards per channel, and `combined_v5/` has 22 combined cards per
channel.

The v5 robust Combine scan is complete. `outputs_v5/eeg` and
`outputs_v5/mmg` each contain 22 expected-limit ROOT files and 22 Combine
logs. All 44 ROOT files contain the five finite, ordered expected quantiles,
and the production logs contain no recorded fit-failure warning. The extracted
tables and AN-ready plots are kept separately from the older production:

```text
AN260710_limit_20260710/tables_v5/{eeg,mmg}/
AN260710_limit_20260710/plots_v5/
```

Retain these v5 outputs for audit. The intended next production changes the
signal function, so a v5-to-new expected-limit comparison is not a required
approval criterion. The older `tables/` and `plots/` directories are retained
only for historical comparison and audit.

### Unapproved v6 background candidate

The following is a background implementation candidate for a possible new
production; it has not been approved. The currently audited candidate replaces
only the v5 background RooMultiPdf with the bias-validated family and therefore
still contains the v5 signal PDF and nuisance dependencies. The intended final
production will use a changed signal function. The candidate background
configuration is:

- `dimensionless_rawmapped_fixed_endpoint_orthodijet`;
- Dijet logarithm pivot 7.5 GeV;
- VV/Atlas endpoint powers fixed to 10;
- order 2 for Dijet, VV, and Atlas; and
- continuous background parameters and `pdf_index` decorrelated by
  year-channel combination.

The workspace builder fits each background family to data and requires valid
fit/covariance, finite positive central densities, finite domain corners, and
non-boundary fitted parameters. The card builder keeps the endpoint parameters
fixed by omitting their `flatParam` declarations.

The focused Atlas-range candidate keeps `atlas_2` in `[0.2, upper]` for 2017e,
2017m, and 2018m, and uses the bias-validated `[-0.2, upper]` range for 2018e.
The workspace audit is complete with 22 workspaces in each of
`shape_workspaces_v6_candidate_atlas2m0p2/{2017e,2018e,2017m,2018m}`, 264
passing rows in its `background_fit_domain_audit.tsv`, fit status 0 and
covariance quality 3 for every family, and no boundary, central-density, or
domain-corner failure. The smallest boundary-distance fraction is 0.0838 for
2018e M250 Atlas. A toy-calibrated final-model GOF is still required. Before
cards are built, generate source workspaces containing the chosen signal
function, rebuild the candidate background into a fresh directory, and repeat
the final signal-dependency and 88-workspace audit. Confirm that the bias toys
use the same signal function; a changed signal template requires fresh closure.
Do not run `--cards-only` on the current v5-signal candidate workspaces as the
final production. The current `combined_v6_candidate_atlas2m0p2` path must not
be used as the final input. If a limit scan is subsequently approved, define
fresh final workspace, card, combined-card, and output paths and generate only
a dry-run manifest first.

Do not submit without another explicit decision. Candidate production passing
its technical checks is not sufficient for promotion. Validate the new blind
expected limits, but do not require numerical agreement with v5 because the
signal function changes. Keep v5 outputs unchanged for audit.

To isolate whether the low-mass v4-to-v5 shift comes from the continuous
background coefficients or from the discrete `pdf_index`, prepare the focused
250/500 GeV four-way A/B test with:

```bash
./prepare_background_correlation_ab.sh
```

This creates `bkgcorr_ab/` cases `sh-sh`, `sh-di`, `di-sh`, and `di-di`,
where `sh` and `di` mean shared and year-decorrelated, respectively. The
first token describes the eight continuous background parameters and the
second describes `pdf_index`. The default invocation only prepares and
dry-runs the 16-job manifest. After reviewing the generated cards, submit with:

```bash
./prepare_background_correlation_ab.sh --submit
```

After all jobs finish, activate the `llgm` Python environment and run:

```bash
python3 summarize_background_correlation_ab.py
```

The CSV and plot are written under `bkgcorr_ab/summary/`. This test changes
only the year correlation model; signal, data, background formulas and bounds,
normalization treatment, POI range, and robust minimizer options stay fixed.

The focused test is complete. All 16 jobs produced valid ordered expected
quantiles without the configured fit-failure signatures. The median result
shows that continuous-parameter decorrelation drives the low-mass shift:
`di-sh / sh-sh` is 1.678 and 1.581 for eeg at 250 and 500 GeV, and 0.700
and 0.753 for mmg. Index-only decorrelation changes the eeg medians by about
-3.5% and -3.9% and leaves the two mmg medians unchanged. Once the continuous
parameters are decorrelated, additionally decorrelating `pdf_index` changes
the medians by at most 1.6%.

To decompose the separate 17--21% legacy-230726-to-v4-robust shift at 250 GeV,
prepare the controlled 250/500 GeV test with:

```bash
./prepare_legacy_v4_ab.sh
```

It creates four short cases under `AN260710_limit_20260710/legacy_v4_ab/`:

```text
ll  legacy signal + legacy nuisances
fl  final signal + legacy nuisances
fs  final signal + v4 scale/resolution nuisances
fv  final signal + full v4 nuisances
```

All four cards use the same legacy background and data workspaces, signal
rates, shared background coefficients and `pdf_index`, and current robust
Combine options. Thus `fl/ll` isolates the nominal signal-PDF update,
`fs/fl` isolates the scale/resolution nuisance implementation, and `fv/fs`
isolates the remaining normalization-systematic updates. The additional
`ll/legacy-230726` and `v4-robust/fv` comparisons test reproduction across the
old and current Combine/runtime paths. This test does not introduce the final
bias-study dimensionless background basis.

The default command writes and validates the 16 cards and Condor manifests but
does not submit. After review, submit and summarize with:

```bash
./prepare_legacy_v4_ab.sh --submit
python3 summarize_legacy_v4_ab.py
```

The summary CSVs and plot are written under `legacy_v4_ab/summary/`.

The 44 independent v5 mass/channel limits can be submitted to HTCondor with:

```bash
./submit_combine_limits_condor.sh --dry-run
./submit_combine_limits_condor.sh --skip-existing
```

The first command prepares and inspects the 44-job manifest without submitting.
The second queues one robust AsymptoticLimits job per missing mass/channel. It
uses `combined_v5/{eeg,mmg}` as input and writes the normal ROOT files and
Combine logs under `outputs_v5/{eeg,mmg}`. Condor scheduler logs are kept in
`outputs_v5/condor/logs`. Failed jobs are held rather than silently removed.
Do not run the same mass locally and through Condor at the same time.

## Luminosity Correlations

The 2017+2018 combined cards use a split luminosity treatment to avoid double
counting correlated Run-2 luminosity components:

```text
lumi_2017      lnN  1.0222  -       -       -
lumi_2018      lnN  -       -       1.0249  -
lumi_cor1718   lnN  1.006   -       1.002   -
```

The per-year lines are residual uncorrelated components after removing the
correlated terms from the total 2017 and 2018 luminosity uncertainties:

```text
sqrt(2.3^2 - 0.6^2) = 2.22%
sqrt(2.5^2 - 0.2^2) = 2.49%
```

When adding 2016 later, extend the same split scheme rather than adding a
correlated Run-2 luminosity nuisance on top of full per-year total
uncertainties.

Full Run 2 preparation is documented in `limit/full_run2/README.md`. Use
`limit/prepare_full_run2_combination.py --audit-only` to validate the
authoritative 2016-card manifest, exact hashes, mass coverage, shape-file
references, and the explicit nuisance-correlation policy before creating any
combined card. The recovered external legacy cards through 5000 GeV can be
inventoried with `limit/inventory_legacy_2016_cards.py`, but remain
unvalidated; no authoritative 2016 statistical model is currently stored in
this repository.
