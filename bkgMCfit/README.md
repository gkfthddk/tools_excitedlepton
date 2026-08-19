# bkgMCfit

Background fit validation macros imported from the old CMSSW area:

`/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/bkgMCfit`

Only source macros, execution wrapper, and input file lists are tracked here.
Generated PNG/PDF/ROOT outputs are ignored and should be written under `plots/`.

## Environment

```bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src
cmsenv
cd /u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools
```

## Inputs

Input list files live in `bkgMCfit/input_lists/`.

- `list_17e3`, `list_17m3`, `list_18e3`, `list_18m3`: legacy DY-only weighted background MC lists used by `fit_bkgmc_unbin_likelihood_forEXONH_fitquality_param.C`.
- `list_17e_allbkg`, `list_17m_allbkg`, `list_18e_allbkg`, `list_18m_allbkg`: full weighted background compositions used by the fixed-endpoint F-test.
- `data10_17e`, `data10_17m`, `data10_18e`, `data10_18m`: reduced data lists used by `fit_bkgmc_unbin_likelihood_forEXONH_fitquality_forData.C`.
- `list_2017edata`, `list_2017mdata`, `list_2018edata`, `list_2018mdata`: full data lists kept for reference.

Override the list location if needed:

```bash
export LLGM_BKGMCFIT_INPUT_DIR=/path/to/input_lists
```

## Running

Single MC fit:

```bash
bkgMCfit/run_bkg_fit.sh --mode mc --yearch 2017e --fitfn Dijet2
```

Single data fit:

```bash
bkgMCfit/run_bkg_fit.sh --mode data --yearch 2017e --fitfn Dijet2
```

Presets equivalent to the old focused scripts:

```bash
bkgMCfit/run_bkg_fit.sh --preset mc-default
bkgMCfit/run_bkg_fit.sh --preset data-default
```

Full data scan equivalent to the old `exedata10.sh` flow:

```bash
bkgMCfit/run_bkg_fit.sh --preset data-full
```

## Fixed-Endpoint Revalidation

The final bias candidate fixes the VV and Atlas endpoint powers to 10 and uses
the centered dimensionless raw-mapped denominator deformation. Revalidate that
choice at the 250 GeV pivot for each analysis category with:

```bash
for yearch in 2017e 2017m 2018e 2018m; do
  bkgMCfit/run_fixed_endpoint_ftest.sh --mode mc --yearch "${yearch}"
done
```

This fits the corresponding weighted background-MC list (`list_*_allbkg`, weight
`Wsfl1`) over the same 250--9000 GeV observable range used by the bias
workspaces. The list follows the established plotting composition:
DY + ZG + ZG_Pt130 + TTG + WW + WZ + ZZ. The legacy `list_18e3` is DY-only and
does not have enough events for this test. The validation writes `fit_summary.csv`,
`comparisons.csv`, and per-model fit plots under
`bkgMCfit/plots/fixed_endpoint_ftest_2018e_M250_mc/`.

The comparisons answer three separate questions:

- `order1_vs_order2`: is the centered quadratic deformation required?
- `order2_vs_order3`: is another high-order deformation required?
- `fixed_vs_float_endpoint`: does the validation sample significantly prefer releasing the
  endpoint power from 10?

For weighted MC, `primary_p` is the log-binned, sum-of-weights-squared
Pearson/F-test result. The weighted unbinned likelihood ratio is diagnostic
only because ordinary Wilks calibration does not apply directly to weighted
events. A primary p-value below 0.05 favors the more complex model, provided
both fits have status 0 and covariance quality at least 2.

### Current model-order result

The 30-log-bin weighted-MC result is not a universal order-2 selection:

- `order1_vs_order2`: every channel and family favors order 2;
- `order2_vs_order3`: 2017e, 2017m, and 2018m keep order 2, while 2018e favors
  order 3 for Dijet, VV, and Atlas (`p=0.0383`, `0.00750`, and `0.00576`);
- `fixed_vs_float_endpoint`: all tested VV/Atlas cases keep the fixed endpoint.

The 2018e order-3 fits have acceptable status/covariance quality and interior
coefficients. The weighted pseudo-likelihood ratio and 10% data cross-check do
not favor order 3. Fixed-endpoint order 2 is nevertheless retained as the
common final nominal for all four year-channels: its fit quality is adequate,
the complementary checks do not corroborate a need for order 3, a
channel-specific extra deformation is not justified by this one approximate
binned weighted-MC test alone, and the order-2 setup passes the full
four-channel 1000-toy closure. Record the 2018e result as a diagnostic exception
rather than describing order 2 as a universal F-test conclusion.

The following predeclared binning scan is optional robustness work, not a
prerequisite for retaining the nominal order 2. Run each bin count separately,
without overwriting the nominal output:

```bash
for bins in 20 25 30 40 50; do
  bkgMCfit/run_fixed_endpoint_ftest.sh --mode mc --yearch 2018e --bins "${bins}" --output-dir "/tmp/fixed_endpoint_ftest_2018e_bins${bins}"
done
```

Do not select a binning after looking for the preferred decision. An
order-3-truth closure is likewise optional and must not be used for post-hoc
model tuning.

The previously established 10% data sample remains available as a secondary
cross-check:

```bash
bkgMCfit/run_fixed_endpoint_ftest.sh --mode data10
```

Full SR data is intentionally not exposed by this wrapper before formal
unblinding.

Do not treat centering at `M=250 GeV` as a separate physical model. It is a
coordinate choice; the endpoint and polynomial order tests are the physical
model checks.

Output directory defaults to `bkgMCfit/plots/` and can be overridden:

```bash
export LLGM_BKGMCFIT_OUTPUT_DIR=/tmp/bkgMCfit_plots
```

## Notes

The imported macros still preserve the original fit-function definitions and parameter ranges. Cleanup done during import is limited to:

- separate tracked inputs from generated plots;
- make input and output paths independent of the current working directory;
- add missing includes for ROOT 6 ACLiC;
- avoid RooPlot object-index lookup for pull plots by naming the fit curve;
- fail early when an input list is missing or loads no events.
