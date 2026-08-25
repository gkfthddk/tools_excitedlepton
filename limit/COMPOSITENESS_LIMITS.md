# Expected compositeness-scale limits

`draw_compositeness_limits.py` converts blind expected cross-section upper
limits into lower limits on the compositeness scale by solving

```text
sigma_theory(M*, Lambda) = sigma_limit(M*)
```

at each mass and expected quantile. It uses piecewise log-log interpolation in
Lambda and never extrapolates in the default `grid` mode.

## Required theory input

The preferred format is a normalized, long-form table:

```text
mass_GeV Lambda_TeV sigma_times_B_fb
250      20         1.92
250      25         0.82
250      30         0.41
...
```

The cross section must already be the final retained `sigma * B` in fb. If the
source is LO, apply the retained mass-dependent NLO k-factor exactly once while
preparing this table and record that provenance separately. The plotting tool
does not accept `sigma_LO_fb` or `sigma_LO_pb` as a substitute.

The repository curve schema is also accepted:

```text
curve        mass_GeV sigma_times_B_fb
LambdaEqMass 250      6.43e6
Lambda10     250      30.6
Lambda15     250      6.06
Lambda25     250      0.822
```

By default, for every plotted mass, the theory points must:

- include at least two distinct Lambda values in the valid region
  `Lambda >= M*`;
- have positive finite cross sections;
- decrease strictly as Lambda increases; and
- bracket all five expected cross-section quantiles.

The tool rejects duplicate/conflicting points, non-monotonic theory, malformed
or unordered limit quantiles, missing mass points, and any requested
extrapolation.

## Displaying the `Lambda < M*` region

Use `--include-lambda-below-mass` to retain bracketed solutions below the
`Lambda = M*` boundary. The plot draws those solutions inside the hatched
`Lambda < M*` region. This mode uses only points present in the source theory
grid and still rejects extrapolation and missing mass points.

```bash
python limit/draw_compositeness_limits.py \
  --channel eeg \
  --limits-csv limit/AN260710_limit_20260710/tables/eeg/expected_limits_eeg_1718_AN260710.csv \
  --theory-grid limit/theory_grid_compositeness_230626_nlo.csv \
  --output-prefix limit/AN260710_limit_20260710/plots/compositeness_eeg_v4_belowm_230626 \
  --allow-partial \
  --include-lambda-below-mass
```

The conversion CSV records whether the median or 95% band enters
`Lambda < M*`. The JSON records the affected masses and uses a status ending
in `_with_lambda_below_mstar`. This display mode does not supply the missing
5500 or 6000 GeV theory grids and does not reproduce the legacy manual 6000
GeV prescription.

## Legacy power-law reproduction

The recovered workbook converted cross-section limits with a separate rounded
inverse power formula at each of 11 masses:

```text
Lambda_GeV = A(M*) * sigma_limit_fb ^ b(M*)
```

The audited constants, original chart fit ranges, and workbook provenance are
tracked in `legacy_compositeness_power_fits_230626.csv`. Reproduce that method
explicitly with:

```bash
python limit/draw_compositeness_limits.py \
  --channel eeg \
  --limits-csv limit/AN260710_limit_20260710/tables/eeg/expected_limits_eeg_1718_AN260710.csv \
  --conversion-mode legacy-power \
  --include-legacy-manual-6000 \
  --allow-partial \
  --output-prefix limit/AN260710_limit_20260710/plots/compositeness_eeg_v4_legacy_power_230626
```

This mode evaluates the legacy formulas outside their original cross-section
fit ranges, matching the legacy procedure. The output CSV marks each affected
quantile with an `*_extrapolated` column. The JSON records the coefficient
table hash, all formulas, extrapolated masses, and extrapolated-quantile count.
The figure is labelled `Legacy power-law + manual 6000 reproduction`. Its
x-axis starts at 250 GeV by default; override this only with an explicit
`--x-min` value.

The workbook formulas were fitted to its cached `average[fb]` chart values
before the repository NLO k-factor. The mode therefore serves as a legacy
audit/reproduction. It does not synthesize formulas at missing masses. With
`--include-legacy-manual-6000`, it appends the exact 230719 hardcoded 6000 GeV
values from `legacy_compositeness_manual_points_230719.csv`. That row records
`limit_source_mass_GeV = 5000`, has conversion method
`legacy_manual_hardcoded_230719`, and is drawn with an open median marker. It
is not interpreted as a conversion of the current 6000 GeV cross-section
limit. No 5500 GeV point is added.

## Final command

After a complete multiple-Lambda grid has been validated:

```bash
eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"
micromamba activate llgm

python limit/draw_compositeness_limits.py \
  --channel eeg \
  --limits-csv limit/AN260710_limit_20260710/tables_v5/eeg/expected_limits_eeg_1718_AN260710_v5.csv \
  --theory-grid limit/theory_grid_eeg_compositeness_nlo.tsv \
  --output-prefix limit/AN260710_limit_20260710/plots_v5/compositeness_eeg_v5
```

The command writes:

```text
compositeness_eeg_v5.csv   converted values and theory coverage
compositeness_eeg_v5.json  provenance hashes and validation status
compositeness_eeg_v5.pdf   vector plot
compositeness_eeg_v5.png   presentation image
```

Existing artifacts are not overwritten by default. Use a new output prefix,
or pass `--force` only after confirming that replacement is intended.

The 68% and 95% Lambda bands reverse the cross-section quantile ordering:

```text
Lambda 68% lower = inverse(exp_p1s)
Lambda 68% upper = inverse(exp_m1s)
Lambda 95% lower = inverse(exp_p2s)
Lambda 95% upper = inverse(exp_m2s)
```

This is required because a larger cross-section upper limit gives a weaker,
lower compositeness-scale limit.

## Current repository input

The normalized recovered grid is:

```text
limit/theory_grid_compositeness_230626_nlo.csv
```

It is generated from the ignored local workbook `Cross-section_230626.xlsx`,
sheet `Compositeness scale_230626`, by:

```bash
python limit/extract_compositeness_theory_grid.py --check
```

The tracked CSV records the source SHA-256, cached workbook LO average,
mass-dependent retained NLO k-factor, final `sigma_times_B_fb`, validity of
`Lambda >= M*`, source cell, and average audit fields. It contains all 149
recovered rows at 11 masses; 142 rows satisfy `Lambda >= M*`. Six rows are
flagged because numeric-looking log values were stored as Excel text and were
excluded from the workbook's cached `AVERAGE`. The cached workbook averages
are preserved for legacy reproducibility and are not silently recomputed.

To regenerate the tracked CSV after reviewing the workbook and its hash:

```bash
python limit/extract_compositeness_theory_grid.py --force
python limit/extract_compositeness_theory_grid.py --check
```

This recovered grid still does not cover the final 22-mass limit grid. Use it
with `--allow-partial` for diagnostics; do not interpolate missing masses or
extrapolate unbracketed Lambda limits.

With the current v5 blind expected limits, full five-quantile bracketing
converts 10/22 `eeg` masses and 3/22 `mmg` masses. These counts were validated
with `--allow-partial --validate-only` and confirm that the grid is not final.

`theory_curves_compositeness_scales.tsv` is useful for an audit preview, but it
does not cover all 22 masses and all required Lambda brackets. Strict mode must
therefore fail with that table. To inspect only the bracketed subset:

```bash
python limit/draw_compositeness_limits.py \
  --channel eeg \
  --limits-csv limit/AN260710_limit_20260710/tables_v5/eeg/expected_limits_eeg_1718_AN260710_v5.csv \
  --theory-grid limit/theory_grid_compositeness_230626_nlo.csv \
  --output-prefix /u/user/yulee/tmp/compositeness_eeg_v5_partial_230626 \
  --allow-partial
```

Partial plots carry a visible `PARTIAL THEORY COVERAGE` watermark. Their JSON
status is `partial_theory_coverage`, or
`partial_theory_coverage_with_lambda_below_mstar` when the below-mass display
mode is enabled. They are diagnostics and must not be used as final AN or
paper results.

Do not replace missing grid coverage with an implicit `Lambda^-4`
extrapolation. Use the explicit `legacy-power` audit mode when the recovered
workbook behavior is required; its exponents are mass dependent and its
extrapolations remain visible in the output provenance.
