#!/usr/bin/env python3
"""Compare a scale-aware KDE response with the actual shifted signal MC."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import ROOT


TOOLS_DIR = Path(__file__).resolve().parents[2]
GOF_SCRIPT = TOOLS_DIR / "sigfit" / "nominal_gof_260825" / "run_nominal_signal_gof.py"
TEMPLATE_CV_SCRIPT = (
    TOOLS_DIR / "sigfit" / "template_gof_260825" / "run_template_cv.py"
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_kde(name: str, observable, values, weights, rho: float):
    weight_var = ROOT.RooRealVar(f"weight_{name}", "weight", 1.0, 0.0, 1.0e6)
    variables = ROOT.RooArgSet(observable, weight_var)
    data = ROOT.RooDataSet(
        f"data_{name}", name, variables, ROOT.RooFit.WeightVar(weight_var)
    )
    for value, weight in zip(values, weights):
        observable.setVal(float(value))
        weight_var.setVal(float(weight))
        data.add(variables, float(weight))
    pdf = ROOT.RooKeysPdf(
        f"kde_{name}",
        name,
        observable,
        data,
        ROOT.RooKeysPdf.MirrorBoth,
        rho,
    )
    return pdf, data, weight_var


def evaluate(pdf, observable, grid: np.ndarray) -> np.ndarray:
    obs_set = ROOT.RooArgSet(observable)
    density = np.empty_like(grid)
    for index, value in enumerate(grid):
        observable.setVal(float(value))
        density[index] = pdf.getVal(obs_set)
    integral = float(np.trapz(density, grid))
    if not np.isfinite(integral) or integral <= 0.0:
        raise RuntimeError(f"invalid density integral for {pdf.GetName()}")
    return density / integral


def probabilities(density: np.ndarray, grid: np.ndarray, edges: np.ndarray):
    cdf = np.concatenate(
        ([0.0], np.cumsum(0.5 * (density[:-1] + density[1:]) * np.diff(grid)))
    )
    result = np.diff(np.interp(edges, grid, cdf))
    if np.any(result <= 0.0) or not np.all(np.isfinite(result)):
        raise RuntimeError("invalid diagnostic bin probability")
    return result / result.sum()


def weighted_quantiles(values, weights, quantiles):
    order = np.argsort(values)
    ordered_values = values[order]
    cumulative = np.cumsum(weights[order])
    cumulative /= cumulative[-1]
    return [float(np.interp(q, cumulative, ordered_values)) for q in quantiles]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--tree", type=Path, required=True)
    parser.add_argument("--nuisance", required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--rho", type=float, default=1.0)
    parser.add_argument("--bins", type=int, default=30)
    parser.add_argument("--step", type=float, default=1.0)
    parser.add_argument("--comparison-min", type=float, required=True)
    parser.add_argument("--comparison-max", type=float, required=True)
    args = parser.parse_args()
    if args.rho <= 0.0 or args.bins < 10 or args.step <= 0.0:
        parser.error("rho and step must be positive, and bins must be at least 10")

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    gof = load_module("nominal_gof_tools", GOF_SCRIPT)
    template = load_module("template_cv_tools", TEMPLATE_CV_SCRIPT)

    workspace_file = ROOT.TFile.Open(str(args.workspace), "READ")
    if not workspace_file or workspace_file.IsZombie():
        raise RuntimeError(f"cannot open {args.workspace}")
    workspace = workspace_file.Get("workspace")
    signal = workspace.pdf("signal") if workspace else None
    observable = workspace.var("mllg") if workspace else None
    nuisance = workspace.var(args.nuisance) if workspace else None
    up_rel = workspace.var("egm_scale_up_rel") if workspace else None
    down_rel = workspace.var("egm_scale_down_rel") if workspace else None
    if not signal or not observable or not nuisance or not up_rel or not down_rel:
        raise RuntimeError("workspace is missing scale-aware KDE objects")
    minimum = float(observable.getMin())
    maximum = float(observable.getMax())
    if not minimum <= args.comparison_min < args.comparison_max <= maximum:
        parser.error("comparison range must be inside the workspace range")
    grid = np.linspace(
        args.comparison_min,
        args.comparison_max,
        int(round((args.comparison_max - args.comparison_min) / args.step)) + 1,
    )

    tree_file = ROOT.TFile.Open(str(args.tree), "READ")
    if not tree_file or tree_file.IsZombie():
        raise RuntimeError(f"cannot open {args.tree}")
    tree = tree_file.Get("SSBMiniTree")
    branches = ["mllg", "mllgEGMsd", "mllgEGMsu", "Wpu"]
    if not tree or any(not tree.GetBranch(branch) for branch in branches):
        raise RuntimeError("signal tree is missing an EGM scale comparison branch")
    arrays = ROOT.RDataFrame(tree).AsNumpy(branches)
    weights_all = np.asarray(arrays["Wpu"], dtype=float)
    values_all = {
        "nominal": np.asarray(arrays["mllg"], dtype=float),
        "down": np.asarray(arrays["mllgEGMsd"], dtype=float),
        "up": np.asarray(arrays["mllgEGMsu"], dtype=float),
    }
    samples = {}
    for name, values in values_all.items():
        selected = (
            np.isfinite(values)
            & np.isfinite(weights_all)
            & (weights_all > 0.0)
            & (values >= minimum)
            & (values <= maximum)
        )
        samples[name] = (values[selected], weights_all[selected])
        if len(samples[name][0]) == 0:
            raise RuntimeError(f"empty {name} signal sample")

    actual_obs = ROOT.RooRealVar("actual_mllg", "actual shifted mass", minimum, maximum)
    kde_objects = {}
    actual_density = {}
    for name in ("nominal", "down", "up"):
        values, weights = samples[name]
        kde_objects[name] = make_kde(name, actual_obs, values, weights, args.rho)
        actual_density[name] = evaluate(kde_objects[name][0], actual_obs, grid)

    predicted_density = {}
    for name, theta in (("down", -1.0), ("nominal", 0.0), ("up", 1.0)):
        nuisance.setVal(theta)
        predicted_density[name] = evaluate(signal, observable, grid)
    nuisance.setVal(0.0)

    actual_means = {
        name: float(np.trapz(grid * density, grid))
        for name, density in actual_density.items()
    }
    predicted_means = {
        name: float(np.trapz(grid * density, grid))
        for name, density in predicted_density.items()
    }
    results = {}
    for name, theta, expected_shift in (
        ("down", -1.0, float(down_rel.getVal())),
        ("up", 1.0, float(up_rel.getVal())),
    ):
        values, weights = samples[name]
        in_comparison_range = (
            (values >= args.comparison_min) & (values <= args.comparison_max)
        )
        values = values[in_comparison_range]
        weights = weights[in_comparison_range]
        edges = template.weighted_quantile_edges(
            values,
            weights,
            args.comparison_min,
            args.comparison_max,
            args.bins,
        )
        sumw, sumw2 = gof.weighted_histogram(values, weights, edges)
        varied_probability = probabilities(predicted_density[name], grid, edges)
        nominal_probability = probabilities(predicted_density["nominal"], grid, edges)
        varied_deviance, effective_counts = gof.bohm_zech_deviance(
            sumw, sumw2, sumw.sum() * varied_probability
        )
        nominal_deviance, _ = gof.bohm_zech_deviance(
            sumw, sumw2, sumw.sum() * nominal_probability
        )
        actual = actual_density[name]
        predicted = predicted_density[name]
        total_variation = 0.5 * float(np.trapz(np.abs(actual - predicted), grid))
        midpoint = 0.5 * (actual + predicted)
        positive = (actual > 0.0) & (predicted > 0.0) & (midpoint > 0.0)
        js_divergence = 0.5 * float(
            np.trapz(
                actual[positive] * np.log(actual[positive] / midpoint[positive])
                + predicted[positive]
                * np.log(predicted[positive] / midpoint[positive]),
                grid[positive],
            )
        )
        actual_shift = actual_means[name] / actual_means["nominal"] - 1.0
        predicted_shift = predicted_means[name] / predicted_means["nominal"] - 1.0
        mean_tolerance = max(1.0e-4, 0.20 * abs(actual_shift))
        results[name] = {
            "theta": theta,
            "expected_table_relative_shift": expected_shift,
            "actual_kde_mean_GeV": actual_means[name],
            "predicted_mean_GeV": predicted_means[name],
            "actual_relative_mean_shift": actual_shift,
            "predicted_relative_mean_shift": predicted_shift,
            "mean_shift_difference": predicted_shift - actual_shift,
            "mean_shift_tolerance": mean_tolerance,
            "mean_shift_agreement_pass": abs(predicted_shift - actual_shift)
            <= mean_tolerance,
            "nominal_response_deviance": nominal_deviance,
            "varied_response_deviance": varied_deviance,
            "varied_over_nominal_deviance": varied_deviance / nominal_deviance,
            "varied_response_improves_deviance": varied_deviance <= nominal_deviance,
            "total_variation_distance": total_variation,
            "total_variation_threshold": 0.02,
            "total_variation_pass": total_variation <= 0.02,
            "jensen_shannon_divergence": js_divergence,
            "minimum_bin_effective_events": float(np.min(effective_counts)),
        }

    common = (
        np.isfinite(values_all["nominal"])
        & np.isfinite(values_all["up"])
        & np.isfinite(values_all["down"])
        & np.isfinite(weights_all)
        & (weights_all > 0.0)
        & (values_all["nominal"] > 0.0)
    )
    event_shift_summary = {}
    for name in ("down", "up"):
        shifts = values_all[name][common] / values_all["nominal"][common] - 1.0
        event_shift_summary[name] = {
            "weighted_quantiles_16_50_84": weighted_quantiles(
                shifts, weights_all[common], [0.16, 0.50, 0.84]
            ),
            "weighted_ratio_of_means": float(
                np.sum(weights_all[common] * values_all[name][common])
                / np.sum(weights_all[common] * values_all["nominal"][common])
                - 1.0
            ),
        }

    report = {
        "workspace": str(args.workspace.resolve()),
        "tree": str(args.tree.resolve()),
        "nuisance": args.nuisance,
        "rho": args.rho,
        "workspace_range_GeV": [minimum, maximum],
        "comparison_range_GeV": [args.comparison_min, args.comparison_max],
        "actual_nominal_mean_GeV": actual_means["nominal"],
        "predicted_nominal_mean_GeV": predicted_means["nominal"],
        "event_level_shift_summary": event_shift_summary,
        "variations": results,
        "comparison_pass": all(
            result["mean_shift_agreement_pass"]
            and result["varied_response_improves_deviance"]
            and result["total_variation_pass"]
            for result in results.values()
        ),
    }

    nominal_cdf = np.concatenate(
        (
            [0.0],
            np.cumsum(
                0.5
                * (actual_density["nominal"][:-1] + actual_density["nominal"][1:])
                * np.diff(grid)
            ),
        )
    )
    plot_min = float(np.interp(0.001, nominal_cdf, grid))
    plot_max = float(np.interp(0.999, nominal_cdf, grid))
    visible = (grid >= plot_min) & (grid <= plot_max)
    plt.style.use(hep.style.CMS)
    fig, axes = plt.subplots(
        2,
        2,
        figsize=(13.0, 7.5),
        sharex="col",
        constrained_layout=True,
        gridspec_kw={"height_ratios": [3.2, 1.0]},
    )
    for column, name in enumerate(("down", "up")):
        axis = axes[0, column]
        ratio_axis = axes[1, column]
        axis.plot(
            grid[visible], actual_density[name][visible], color="#222222",
            label=f"Actual EGM {name} KDE",
        )
        axis.plot(
            grid[visible], predicted_density[name][visible], color="#D1495B",
            label=f"Scale-aware $\\theta={results[name]['theta']:+.0f}$",
        )
        axis.plot(
            grid[visible], predicted_density["nominal"][visible],
            color="#4C78A8", linestyle="--", label=r"Scale-aware $\theta=0$",
        )
        denominator = actual_density[name]
        ratio_valid = visible & (denominator > 1.0e-4 * np.max(denominator))
        ratio_axis.plot(
            grid[ratio_valid], predicted_density[name][ratio_valid] / denominator[ratio_valid],
            color="#D1495B",
        )
        ratio_axis.plot(
            grid[ratio_valid],
            predicted_density["nominal"][ratio_valid] / denominator[ratio_valid],
            color="#4C78A8", linestyle="--",
        )
        ratio_axis.axhline(1.0, color="#777777", linewidth=1.0)
        axis.set_title(f"2018e M250, EGM {name}")
        axis.legend(frameon=False, fontsize=10)
        ratio_axis.set_xlabel(r"$M_{\ell\ell\gamma}$ [GeV]")
        ratio_axis.set_xlim(plot_min, plot_max)
        ratio_axis.set_ylabel("Pred./actual")
    axes[0, 0].set_ylabel("Unit-normalized density")
    fig.savefig(args.output_prefix.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(args.output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    args.output_prefix.with_suffix(".json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    tree_file.Close()
    workspace_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["comparison_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
