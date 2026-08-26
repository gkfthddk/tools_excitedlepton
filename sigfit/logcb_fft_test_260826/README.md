# 2018e log-domain CB with RooFFTConvPdf focused test

This candidate-only test keeps the final CB and `RooGaussian` parameters
unchanged. It evaluates the same single-sided CB tail in log space with a
`RooGenericPdf` and retains `RooFFTConvPdf`. It does not modify the validated
v5 workspaces.

`RooNumConvPdf` was rejected during preflight: its required convolution-window
configuration is not preserved by ROOT workspace serialization in this setup.

The three independent jobs test M250, M500, and M750. Each job requires:

- a finite, nonzero signal at EGM nuisance values `-1`, `0`, and `+1` before
  and after `text2workspace.py`;
- a serialized Combine signal of class `RooFFTConvPdf` with the
  `egm_scale_2018` dependency; and
- finite Asimov `MultiDimFit --algo singles --robustFit 1` output with the
  best-fit signal strength within 0.05 of the injected value `r=1`.

Submit from this directory with `./submit_workflow.sh`. Results are written to
`runs/m{250,500,750}/`; `fit_summary.json` and
`combine_workspace_audit.json` are the primary outputs.

## Focused result

Cluster `9209800` completed all three jobs. The serialized Combine workspaces
retain `RooFFTConvPdf`, the `egm_scale_2018` dependency, finite nonzero density,
and numerical area consistent with one at nuisance values `-1`, `0`, and `+1`.

| Mass [GeV] | Best-fit r | 68% interval | Fit time [s] |
| ---: | ---: | ---: | ---: |
| 250 | 1.000005 | [0, 2.261241] | 40 |
| 500 | 1.000003 | [0.343779, 1.455164] | 37 |
| 750 | 1.000002 | [0.621665, 1.322333] | 42 |

M250 recovers the injected central value, but its lower interval is the
configured physical boundary: the profile scan did not find a lower 68%
crossing above `r=0`. This is the previously observed low-sensitivity M250
behavior and is not an interior two-sided interval. The focused test validates
serialization and central Asimov recovery only; it does not promote this
candidate to the nominal signal model.
