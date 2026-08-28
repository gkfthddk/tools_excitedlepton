#!/usr/bin/env python3
"""Validate and plot the nuisance response of a scale-aware KDE workspace."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import ROOT


def evaluate(pdf, observable, nuisance, grid: np.ndarray, theta: float) -> np.ndarray:
    nuisance.setVal(theta)
    obs_set = ROOT.RooArgSet(observable)
    values = np.empty_like(grid)
    for index, mass in enumerate(grid):
        observable.setVal(float(mass))
        values[index] = pdf.getVal(obs_set)
    integral = float(np.trapz(values, grid))
    if not np.isfinite(integral) or integral <= 0.0:
        raise RuntimeError(f"invalid numerical PDF integral at theta={theta}")
    return values / integral


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--nuisance", required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--step", type=float, default=0.5)
    args = parser.parse_args()
    if args.step <= 0.0:
        parser.error("--step must be positive")

    ROOT.gROOT.SetBatch(True)
    root_file = ROOT.TFile.Open(str(args.workspace), "READ")
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {args.workspace}")
    workspace = root_file.Get("workspace")
    if not workspace:
        raise RuntimeError("missing RooWorkspace 'workspace'")
    pdf = workspace.pdf("signal")
    observable = workspace.var("mllg") or workspace.var("Mllg")
    nuisance = workspace.var(args.nuisance)
    up_rel = workspace.var("egm_scale_up_rel")
    down_rel = workspace.var("egm_scale_down_rel")
    if not pdf or not observable or not nuisance or not up_rel or not down_rel:
        raise RuntimeError("workspace is missing signal scale-response objects")

    minimum = float(observable.getMin())
    maximum = float(observable.getMax())
    points = int(round((maximum - minimum) / args.step)) + 1
    grid = np.linspace(minimum, maximum, points)
    curves = {
        theta: evaluate(pdf, observable, nuisance, grid, theta)
        for theta in (-1.0, 0.0, 1.0)
    }
    obs_set = ROOT.RooArgSet(observable)
    roo_integrals = {}
    for theta in (-1.0, 0.0, 1.0):
        nuisance.setVal(theta)
        roo_integrals[theta] = float(
            pdf.createIntegral(obs_set, ROOT.RooFit.NormSet(obs_set)).getVal()
        )
    nuisance.setVal(0.0)

    means = {
        theta: float(np.trapz(grid * curve, grid))
        for theta, curve in curves.items()
    }
    modes = {
        theta: float(grid[int(np.argmax(curve))])
        for theta, curve in curves.items()
    }
    measured = {
        -1.0: means[-1.0] / means[0.0] - 1.0,
        1.0: means[1.0] / means[0.0] - 1.0,
    }
    expected = {-1.0: float(down_rel.getVal()), 1.0: float(up_rel.getVal())}
    differences = {
        theta: measured[theta] - expected[theta] for theta in (-1.0, 1.0)
    }
    tolerances = {
        theta: max(5.0e-5, 0.05 * abs(expected[theta]))
        for theta in (-1.0, 1.0)
    }
    response_pass = bool(
        all(abs(roo_integrals[theta] - 1.0) < 1.0e-9 for theta in roo_integrals)
        and all(abs(differences[theta]) <= tolerances[theta] for theta in differences)
    )

    nominal = curves[0.0]
    cdf = np.concatenate(
        ([0.0], np.cumsum(0.5 * (nominal[:-1] + nominal[1:]) * np.diff(grid)))
    )
    plot_min = float(np.interp(0.001, cdf, grid))
    plot_max = float(np.interp(0.999, cdf, grid))
    visible = (grid >= plot_min) & (grid <= plot_max)
    ratio_valid = visible & (nominal > 1.0e-4 * np.max(nominal))

    plt.style.use(hep.style.CMS)
    fig, (axis, ratio_axis) = plt.subplots(
        2,
        1,
        figsize=(9.0, 7.5),
        sharex=True,
        constrained_layout=True,
        gridspec_kw={"height_ratios": [3.2, 1.0], "hspace": 0.05},
    )
    styles = {
        -1.0: ("#4C78A8", r"$\theta=-1$"),
        0.0: ("#333333", r"$\theta=0$"),
        1.0: ("#D1495B", r"$\theta=+1$"),
    }
    for theta in (-1.0, 0.0, 1.0):
        color, label = styles[theta]
        axis.plot(grid[visible], curves[theta][visible], color=color, label=label)
        ratio_axis.plot(
            grid[ratio_valid],
            curves[theta][ratio_valid] / nominal[ratio_valid],
            color=color,
        )
    axis.set_ylabel("Unit-normalized density")
    axis.legend(frameon=False)
    axis.set_title(f"Scale-aware signal KDE response: {args.nuisance}")
    ratio_axis.axhline(1.0, color="#777777", linewidth=1.0)
    ratio_axis.set_ylabel("Var./nom.")
    ratio_axis.set_xlabel(r"$M_{\ell\ell\gamma}$ [GeV]")
    ratio_axis.set_xlim(plot_min, plot_max)
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output_prefix.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(args.output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    report = {
        "workspace": str(args.workspace.resolve()),
        "nuisance": args.nuisance,
        "theta_values": [-1.0, 0.0, 1.0],
        "roo_integrals": {str(key): value for key, value in roo_integrals.items()},
        "means_GeV": {str(key): value for key, value in means.items()},
        "modes_GeV": {str(key): value for key, value in modes.items()},
        "expected_relative_mean_shifts": {
            str(key): value for key, value in expected.items()
        },
        "measured_relative_mean_shifts": {
            str(key): value for key, value in measured.items()
        },
        "measured_minus_expected": {
            str(key): value for key, value in differences.items()
        },
        "response_tolerances": {
            str(key): value for key, value in tolerances.items()
        },
        "response_pass": response_pass,
        "plot_range_GeV": [plot_min, plot_max],
    }
    args.output_prefix.with_suffix(".json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    root_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if response_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
