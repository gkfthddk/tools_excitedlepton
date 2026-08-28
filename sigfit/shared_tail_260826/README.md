# 2018e Shared-Tail Initial Test

This is a focused statistical test of the existing log-stable
CB-convolved-with-Gaussian signal family. It does not replace the nominal
signal model.

The fit uses the positive-weight unbinned likelihood for 2018e signal MC at
M250, M500, M750, and M1000. `mean`, `sigma`, and `Gsigma` are independent at
each mass. The CB tail parameters are shared across the four masses and fitted
as `alpha = -exp(log_abs_alpha)` and `n = 1 + exp(log_n_minus_one)`.

Each mass retains the fit range from `AN_260710rangefix_final` through
`RooSimultaneous::fitTo(..., Range("fit"), SplitRange(true))`. Weighted
covariance uses `SumW2Error(true)`.

Prepare and submit four independent starts:

```bash
./prepare_run.sh stage1_v1
cd runs/stage1_v1
./submit_workflow.sh
```

After all four jobs finish:

```bash
python3 ../../summarize.py .
```

Proceed to a two-dimensional profile of the shared tail only if at least one
fit is strict-valid and the valid starts converge to the same NLL basin.

## Stage-1 result

The `stage1_v1` run completed four starts in Condor cluster `9209801`. None is
strict-valid. All fits have status 3 and covariance quality 2. The fitted tail
converges near `alpha = -0.049` and `n = 996--1000`; three starts reach the
transformed `n` upper boundary, while the fourth has one core parameter at a
boundary. The four NLL values agree within 0.014, so this is not resolved by
changing the initial seed.

The shared fully-floating tail hypothesis is rejected. Do not run its 2D tail
profile or expand it to other year-channel combinations. The next candidate
must regularize or externally determine the tail; increasing the `n` upper
bound would only extend the observed near-exponential plateau.
