#!/usr/bin/env python3
"""Toy-calibrated weighted GOF for the frozen nominal signal model."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import ROOT
from scipy.optimize import minimize


TOOLS_DIR = Path(__file__).resolve().parents[2]
CHANNELS = {
    "17Estar": ("17", "Estar"),
    "18Estar": ("18", "Estar"),
    "17Mustar": ("17", "Mustar"),
    "18Mustar": ("18", "Mustar"),
}
PARAMETER_NAMES = ("n", "mean", "sigma", "alpha", "Gsigma")


def load_signal_tools():
    path = TOOLS_DIR / "limit" / "plot_legacy_final_signal_shapes.py"
    spec = importlib.util.spec_from_file_location("signal_shape_tools", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_fit_row(path: Path, mass: int) -> dict[str, float]:
    for line in path.read_text().splitlines():
        fields = line.split()
        if fields and int(fields[0]) == mass:
            return {
                "mass": float(fields[0]),
                "fit_min": float(fields[1]),
                "fit_max": float(fields[2]),
                "n": float(fields[3]),
                "mean": float(fields[5]),
                "sigma": float(fields[7]),
                "alpha": float(fields[9]),
                "Gsigma": float(fields[11]),
            }
    raise RuntimeError(f"mass {mass} is missing from {path}")


def load_inputs(label: str, mass: int, fit_min: float, fit_max: float):
    year, star = CHANNELS[label]
    tree_path = Path(
        f"/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
        f"Analysis_SignalTree/output/Official20{year}UL{star}_m{mass}.root"
    )
    efficiency_path = Path(
        f"/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
        f"Analysis_SigSelEffforAll/output/"
        f"pu230315_tuneP_Official20{year}UL{star}_m{mass}.root"
    )
    root_file = ROOT.TFile.Open(str(tree_path))
    efficiency_file = ROOT.TFile.Open(str(efficiency_path))
    if not root_file or root_file.IsZombie() or not efficiency_file or efficiency_file.IsZombie():
        raise RuntimeError(f"failed to open signal inputs for {label} M{mass}")
    tree = root_file.Get("SSBMiniTree")
    histogram = efficiency_file.Get("sflp_Mllg")
    if not tree or not histogram:
        raise RuntimeError(f"missing SSBMiniTree or sflp_Mllg for {label} M{mass}")
    arrays = ROOT.RDataFrame(tree).AsNumpy(["mllg", "Wpu"])
    values = np.asarray(arrays["mllg"], dtype=float)
    weights = np.asarray(arrays["Wpu"], dtype=float)
    selected = (
        np.isfinite(values)
        & np.isfinite(weights)
        & (values >= fit_min)
        & (values <= fit_max)
    )
    values = values[selected]
    weights = weights[selected]
    histogram_mean = float(histogram.GetMean())
    histogram_sigma = float(histogram.GetStdDev())
    root_file.Close()
    efficiency_file.Close()
    if np.any(weights < 0.0):
        raise RuntimeError("GOF does not support negative signal-MC weights")
    positive = weights > 0.0
    values = values[positive]
    weights = weights[positive]
    if values.size == 0:
        raise RuntimeError("GOF requires positive-weight signal MC")
    return values, weights, histogram_mean, histogram_sigma, tree_path


def parameter_bounds(histogram_mean: float, histogram_sigma: float):
    return np.asarray(
        [
            [1.0, 200.0],
            [histogram_mean - 1.5 * histogram_sigma, histogram_mean + histogram_sigma],
            [0.05 * histogram_sigma, histogram_sigma],
            [-0.5, -0.07],
            [1.0e-6, histogram_sigma],
        ],
        dtype=float,
    )


def to_unit(parameters: np.ndarray, bounds: np.ndarray) -> np.ndarray:
    return (parameters - bounds[:, 0]) / (bounds[:, 1] - bounds[:, 0])


def from_unit(unit: np.ndarray, bounds: np.ndarray) -> np.ndarray:
    return bounds[:, 0] + unit * (bounds[:, 1] - bounds[:, 0])


def density_and_cdf(signal_tools, grid: np.ndarray, parameters: np.ndarray):
    values = signal_tools.stable_signal_pdf(
        grid,
        {
            "n": float(parameters[0]),
            "mean": float(parameters[1]),
            "sigma": float(parameters[2]),
            "alpha": float(parameters[3]),
            "Gauss-mean": 0.0,
            "Gsigma": float(parameters[4]),
        },
    )
    increments = 0.5 * (values[:-1] + values[1:]) * np.diff(grid)
    cdf = np.concatenate(([0.0], np.cumsum(increments)))
    cdf /= cdf[-1]
    return values, cdf


def bin_probabilities(
    signal_tools, grid: np.ndarray, edges: np.ndarray, parameters: np.ndarray
) -> np.ndarray:
    _, cdf = density_and_cdf(signal_tools, grid, parameters)
    probabilities = np.diff(np.interp(edges, grid, cdf))
    total = float(probabilities.sum())
    if not np.isfinite(total) or total <= 0.0 or np.any(probabilities <= 0.0):
        raise FloatingPointError("invalid model bin probabilities")
    return probabilities / total


def quantile_edges(
    signal_tools,
    grid: np.ndarray,
    parameters: np.ndarray,
    fit_min: float,
    fit_max: float,
    bins: int,
) -> np.ndarray:
    _, cdf = density_and_cdf(signal_tools, grid, parameters)
    low = float(np.interp(fit_min, grid, cdf))
    high = float(np.interp(fit_max, grid, cdf))
    targets = np.linspace(low, high, bins + 1)
    edges = np.interp(targets, cdf, grid)
    edges[0] = fit_min
    edges[-1] = fit_max
    if np.any(np.diff(edges) <= 0.0):
        raise RuntimeError("nominal quantile binning is not strictly increasing")
    return edges


def weighted_histogram(values: np.ndarray, weights: np.ndarray, edges: np.ndarray):
    sumw, _ = np.histogram(values, bins=edges, weights=weights)
    sumw2, _ = np.histogram(values, bins=edges, weights=weights**2)
    return sumw.astype(float), sumw2.astype(float)


def bohm_zech_deviance(sumw: np.ndarray, sumw2: np.ndarray, expected: np.ndarray):
    valid = (sumw > 0.0) & (sumw2 > 0.0) & (expected > 0.0)
    if not np.all(valid):
        raise FloatingPointError("empty GOF bin encountered")
    n_eff = sumw[valid] ** 2 / sumw2[valid]
    mu_eff = expected[valid] * sumw[valid] / sumw2[valid]
    terms = mu_eff - n_eff + n_eff * np.log(n_eff / mu_eff)
    return float(2.0 * np.sum(terms)), n_eff


def tail_statistic(sumw: np.ndarray, sumw2: np.ndarray, expected: np.ndarray):
    start = int(math.floor(0.8 * len(sumw)))
    observed_tail = np.cumsum(sumw[::-1])[::-1]
    expected_tail = np.cumsum(expected[::-1])[::-1]
    variance_tail = np.cumsum(sumw2[::-1])[::-1]
    pulls = (observed_tail - expected_tail) / np.sqrt(variance_tail)
    return float(np.max(np.abs(pulls[start:])))


def fit_family(
    signal_tools,
    grid: np.ndarray,
    edges: np.ndarray,
    sumw: np.ndarray,
    bounds: np.ndarray,
    initial: np.ndarray,
):
    def objective(unit: np.ndarray) -> float:
        try:
            probabilities = bin_probabilities(
                signal_tools, grid, edges, from_unit(unit, bounds)
            )
        except (FloatingPointError, RuntimeError, ValueError):
            return 1.0e100
        return float(-np.dot(sumw, np.log(probabilities)))

    unit_initial = np.clip(to_unit(initial, bounds), 1.0e-6, 1.0 - 1.0e-6)
    result = minimize(
        objective,
        unit_initial,
        method="L-BFGS-B",
        bounds=[(0.0, 1.0)] * len(PARAMETER_NAMES),
        options={"maxiter": 300, "ftol": 1.0e-10, "gtol": 1.0e-6},
    )
    parameters = from_unit(result.x, bounds)
    boundary_count = int(np.count_nonzero((result.x < 1.0e-4) | (result.x > 1.0 - 1.0e-4)))
    return parameters, result, boundary_count


def sample_values(
    rng: np.random.Generator,
    signal_tools,
    grid: np.ndarray,
    parameters: np.ndarray,
    fit_min: float,
    fit_max: float,
    size: int,
):
    _, cdf = density_and_cdf(signal_tools, grid, parameters)
    low = float(np.interp(fit_min, grid, cdf))
    high = float(np.interp(fit_max, grid, cdf))
    uniforms = rng.uniform(low, high, size=size)
    return np.interp(uniforms, cdf, grid)


def pvalue(observed: float, toys: list[float]) -> float:
    finite = np.asarray([value for value in toys if np.isfinite(value)])
    if finite.size == 0:
        return float("nan")
    return float((1 + np.count_nonzero(finite >= observed)) / (finite.size + 1))


def parameters_dict(values: np.ndarray) -> dict[str, float]:
    return {name: float(value) for name, value in zip(PARAMETER_NAMES, values)}


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def plot_result(
    output_prefix: Path,
    label: str,
    mass: int,
    edges: np.ndarray,
    sumw: np.ndarray,
    sumw2: np.ndarray,
    frozen_expected: np.ndarray,
    refit_expected: np.ndarray,
    summary: dict[str, object],
):
    plt.style.use(hep.style.CMS)
    centers = 0.5 * (edges[:-1] + edges[1:])
    widths = np.diff(edges)
    fig, (top, bottom) = plt.subplots(
        2,
        1,
        figsize=(9.5, 8.0),
        sharex=True,
        gridspec_kw={"height_ratios": (3.2, 1.2), "hspace": 0.05},
    )
    top.errorbar(
        centers,
        sumw / widths,
        yerr=np.sqrt(sumw2) / widths,
        fmt="o",
        color="#222222",
        markersize=4,
        label="Weighted signal MC",
    )
    top.stairs(frozen_expected / widths, edges, color="#D1495B", linewidth=2.0, label="Frozen nominal")
    top.stairs(refit_expected / widths, edges, color="#4C78A8", linewidth=1.8, linestyle="--", label="GOF-bin family refit")
    top.set_ylabel("Weighted events / GeV")
    top.legend(frameon=False, fontsize=12)
    top.set_title(f"Nominal signal GOF: {label}, m(l*) = {mass} GeV", fontsize=16, pad=12)

    frozen_pull = (sumw - frozen_expected) / np.sqrt(sumw2)
    refit_pull = (sumw - refit_expected) / np.sqrt(sumw2)
    bottom.axhspan(-2.0, 2.0, color="#DDDDDD", alpha=0.5)
    bottom.axhline(0.0, color="#333333", linewidth=1.0)
    bottom.plot(centers, frozen_pull, "o", color="#D1495B", markersize=3.5)
    bottom.plot(centers, refit_pull, "s", color="#4C78A8", markersize=3.2)
    bottom.set_ylabel("Pull")
    bottom.set_xlabel("M(llgamma) [GeV]")
    bottom.set_ylim(-6.0, 6.0)
    bottom.text(
        0.02,
        0.04,
        f"p(frozen)={summary['frozen_deviance_pvalue']:.3f}, "
        f"p(family)={summary['family_deviance_pvalue']:.3f}",
        transform=bottom.transAxes,
        fontsize=11,
    )
    fig.savefig(output_prefix.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", choices=sorted(CHANNELS), required=True)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--toys", type=int, default=200)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--bins", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.toys < 1 or args.bins < 10:
        parser.error("--toys must be positive and --bins must be at least 10")

    ROOT.gROOT.SetBatch(True)
    signal_tools = load_signal_tools()
    fit_result = TOOLS_DIR / "sigfit" / "AN_260710_sigfit_final" / "fit_results" / (
        f"AN_260710rangefix_finalmllg{args.label}fitResult.txt"
    )
    row = read_fit_row(fit_result, args.mass)
    values, weights, histogram_mean, histogram_sigma, tree_path = load_inputs(
        args.label, args.mass, row["fit_min"], row["fit_max"]
    )
    frozen = np.asarray([row[name] for name in PARAMETER_NAMES], dtype=float)
    bounds = parameter_bounds(histogram_mean, histogram_sigma)
    if np.any(frozen <= bounds[:, 0]) or np.any(frozen >= bounds[:, 1]):
        raise RuntimeError("frozen nominal parameter is outside the GOF refit bounds")

    grid = np.linspace(0.0, 13000.0, 6501)
    edges = quantile_edges(
        signal_tools,
        grid,
        frozen,
        row["fit_min"],
        row["fit_max"],
        args.bins,
    )
    observed_sumw, observed_sumw2 = weighted_histogram(values, weights, edges)
    frozen_probabilities = bin_probabilities(signal_tools, grid, edges, frozen)
    frozen_expected = observed_sumw.sum() * frozen_probabilities
    frozen_deviance, observed_neff = bohm_zech_deviance(
        observed_sumw, observed_sumw2, frozen_expected
    )
    frozen_tail = tail_statistic(observed_sumw, observed_sumw2, frozen_expected)

    refit, refit_result, refit_boundaries = fit_family(
        signal_tools, grid, edges, observed_sumw, bounds, frozen
    )
    refit_probabilities = bin_probabilities(signal_tools, grid, edges, refit)
    refit_expected = observed_sumw.sum() * refit_probabilities
    family_deviance, _ = bohm_zech_deviance(
        observed_sumw, observed_sumw2, refit_expected
    )
    family_tail = tail_statistic(observed_sumw, observed_sumw2, refit_expected)

    rng = np.random.default_rng(args.seed)
    toy_rows = []
    frozen_deviance_toys = []
    frozen_tail_toys = []
    family_deviance_toys = []
    family_tail_toys = []
    family_fit_failures = 0
    family_boundary_toys = 0
    for toy_index in range(args.toys):
        permuted_weights = rng.permutation(weights)
        frozen_values = sample_values(
            rng,
            signal_tools,
            grid,
            frozen,
            row["fit_min"],
            row["fit_max"],
            len(weights),
        )
        toy_sumw, toy_sumw2 = weighted_histogram(
            frozen_values, permuted_weights, edges
        )
        toy_frozen_expected = toy_sumw.sum() * frozen_probabilities
        try:
            toy_frozen_deviance, _ = bohm_zech_deviance(
                toy_sumw, toy_sumw2, toy_frozen_expected
            )
            toy_frozen_tail = tail_statistic(
                toy_sumw, toy_sumw2, toy_frozen_expected
            )
        except FloatingPointError:
            toy_frozen_deviance = float("nan")
            toy_frozen_tail = float("nan")

        permuted_weights = rng.permutation(weights)
        family_values = sample_values(
            rng,
            signal_tools,
            grid,
            refit,
            row["fit_min"],
            row["fit_max"],
            len(weights),
        )
        toy_sumw, toy_sumw2 = weighted_histogram(
            family_values, permuted_weights, edges
        )
        toy_refit, toy_fit_result, toy_boundaries = fit_family(
            signal_tools, grid, edges, toy_sumw, bounds, refit
        )
        fit_ok = bool(toy_fit_result.success)
        family_boundary_toys += toy_boundaries > 0
        if fit_ok:
            toy_probabilities = bin_probabilities(
                signal_tools, grid, edges, toy_refit
            )
            toy_expected = toy_sumw.sum() * toy_probabilities
            try:
                toy_family_deviance, _ = bohm_zech_deviance(
                    toy_sumw, toy_sumw2, toy_expected
                )
                toy_family_tail = tail_statistic(toy_sumw, toy_sumw2, toy_expected)
            except FloatingPointError:
                fit_ok = False
        if not fit_ok:
            family_fit_failures += 1
            toy_family_deviance = float("nan")
            toy_family_tail = float("nan")

        frozen_deviance_toys.append(toy_frozen_deviance)
        frozen_tail_toys.append(toy_frozen_tail)
        family_deviance_toys.append(toy_family_deviance)
        family_tail_toys.append(toy_family_tail)
        toy_rows.append(
            {
                "toy": toy_index + 1,
                "frozen_deviance": toy_frozen_deviance,
                "frozen_tail_statistic": toy_frozen_tail,
                "family_fit_ok": int(fit_ok),
                "family_fit_boundaries": toy_boundaries,
                "family_deviance": toy_family_deviance,
                "family_tail_statistic": toy_family_tail,
            }
        )

    summary = {
        "year_channel": args.label,
        "mass_GeV": args.mass,
        "fit_range_min_GeV": row["fit_min"],
        "fit_range_max_GeV": row["fit_max"],
        "gof_bins": args.bins,
        "num_events": int(values.size),
        "sum_weights": float(weights.sum()),
        "total_effective_events": float(weights.sum() ** 2 / np.sum(weights**2)),
        "minimum_bin_effective_events": float(np.min(observed_neff)),
        "toys_requested": args.toys,
        "toy_seed": args.seed,
        "frozen_deviance": frozen_deviance,
        "frozen_deviance_pvalue": pvalue(frozen_deviance, frozen_deviance_toys),
        "frozen_tail_statistic": frozen_tail,
        "frozen_tail_pvalue": pvalue(frozen_tail, frozen_tail_toys),
        "family_refit_success": int(refit_result.success),
        "family_refit_message": str(refit_result.message),
        "family_refit_boundary_count": refit_boundaries,
        "family_deviance": family_deviance,
        "family_deviance_pvalue": pvalue(family_deviance, family_deviance_toys),
        "family_tail_statistic": family_tail,
        "family_tail_pvalue": pvalue(family_tail, family_tail_toys),
        "family_toy_fit_failures": family_fit_failures,
        "family_toy_fit_failure_fraction": family_fit_failures / args.toys,
        "family_toy_boundary_count": family_boundary_toys,
        "family_toy_boundary_fraction": family_boundary_toys / args.toys,
        "frozen_parameters": parameters_dict(frozen),
        "family_refit_parameters": parameters_dict(refit),
        "fit_result": str(fit_result.resolve()),
        "signal_tree": str(tree_path.resolve()),
        "bin_edges_GeV": edges.tolist(),
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.output_dir / f"gof_{args.label}_m{args.mass}"
    write_tsv(prefix.with_name(prefix.name + "_toys.tsv"), toy_rows)
    with prefix.with_name(prefix.name + "_summary.json").open("w") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
        handle.write("\n")
    flat_summary = {
        key: value
        for key, value in summary.items()
        if not isinstance(value, (dict, list))
    }
    write_tsv(prefix.with_name(prefix.name + "_summary.tsv"), [flat_summary])
    plot_result(
        prefix,
        args.label,
        args.mass,
        edges,
        observed_sumw,
        observed_sumw2,
        frozen_expected,
        refit_expected,
        summary,
    )
    print(json.dumps(flat_summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
