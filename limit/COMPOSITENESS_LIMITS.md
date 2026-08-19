# Expected compositeness-scale limits

`draw_compositeness_limits.py` converts blind expected cross-section upper
limits into lower limits on the compositeness scale by solving

```text
sigma_theory(M*, Lambda) = sigma_limit(M*)
```

at each mass and expected quantile. It uses piecewise log-log interpolation in
Lambda and never extrapolates.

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

For every plotted mass, the theory points must:

- include at least two distinct Lambda values in the valid region
  `Lambda >= M*`;
- have positive finite cross sections;
- decrease strictly as Lambda increases; and
- bracket all five expected cross-section quantiles.

The tool rejects duplicate/conflicting points, non-monotonic theory, malformed
or unordered limit quantiles, missing mass points, and any requested
extrapolation.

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

`theory_curves_compositeness_scales.tsv` is useful for an audit preview, but it
does not cover all 22 masses and all required Lambda brackets. Strict mode must
therefore fail with that table. To inspect only the bracketed subset:

```bash
python limit/draw_compositeness_limits.py \
  --channel eeg \
  --limits-csv limit/AN260710_limit_20260710/tables_v5/eeg/expected_limits_eeg_1718_AN260710_v5.csv \
  --theory-grid limit/theory_curves_compositeness_scales.tsv \
  --output-prefix /u/user/yulee/tmp/compositeness_eeg_v5_partial_legacy \
  --allow-partial
```

Partial plots carry a visible `PARTIAL THEORY COVERAGE` watermark and their
JSON status is `partial_theory_coverage`. They are diagnostics and must not be
used as final AN or paper results.

Do not replace missing theory coverage with an implicit `Lambda^-4`
extrapolation. The legacy points show mass-dependent departures from a pure
power law, consistent with additional Lambda dependence in `sigma * B`.
