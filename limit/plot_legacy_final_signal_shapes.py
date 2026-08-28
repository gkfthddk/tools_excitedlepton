#!/usr/bin/env python3
"""Compare legacy and final nominal signal PDFs used by the limit model."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import mplhep as hep
import numpy as np
import ROOT
from scipy.ndimage import gaussian_filter1d


CHANNELS = {
    "2017e": (2017, "eeg", "e", "Estar"),
    "2018e": (2018, "eeg", "e", "Estar"),
    "2017m": (2017, "mmg", "m", "Mustar"),
    "2018m": (2018, "mmg", "m", "Mustar"),
}
PARAMETERS = ("mean", "sigma", "alpha", "n", "Gauss-mean", "Gsigma")
FIT_QUALITY_MAX_GEV = 2000.0


def parse_masses(value: str) -> tuple[int, ...]:
    masses = tuple(int(item.strip()) for item in value.split(",") if item.strip())
    if not masses or any(mass <= 0 for mass in masses):
        raise argparse.ArgumentTypeError("masses must be positive integers")
    return masses


def open_signal(path: Path):
    root_file = ROOT.TFile.Open(str(path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open workspace: {path}")
    workspace = root_file.Get("workspace")
    if not workspace:
        raise RuntimeError(f"workspace object is missing: {path}")
    observable = workspace.var("mllg") or workspace.var("Mllg")
    signal = workspace.pdf("signal")
    if not observable or not signal:
        raise RuntimeError(f"signal PDF or observable is missing: {path}")
    return root_file, workspace, observable, signal


def evaluate_pdf(observable, pdf, grid: np.ndarray) -> np.ndarray:
    norm_set = ROOT.RooArgSet(observable)
    values = np.empty_like(grid)
    for index, value in enumerate(grid):
        observable.setVal(float(value))
        values[index] = pdf.getVal(norm_set)
    values = np.clip(values, 0.0, None)
    return values


def stable_signal_pdf(grid: np.ndarray, parameters: dict[str, float]) -> np.ndarray:
    """Evaluate the one-sided CB convolved with a Gaussian without CB overflow."""
    mean = parameters["mean"]
    sigma = parameters["sigma"]
    alpha = parameters["alpha"]
    n = parameters["n"]
    gauss_mean = parameters["Gauss-mean"]
    gauss_sigma = parameters["Gsigma"]

    t = (grid - mean) / sigma
    if alpha < 0.0:
        t = -t
    abs_alpha = abs(alpha)
    core = t >= -abs_alpha
    values = np.empty_like(grid)
    values[core] = np.exp(-0.5 * t[core] ** 2)

    # RooCBShape writes the tail as A/(B-t)^n. Evaluating log(A) and the
    # denominator separately overflows for the fitted n~100, |alpha|~0.08
    # points. This ratio form is algebraically identical and remains finite.
    tail_ratio = (n / abs_alpha - abs_alpha - t[~core]) / (n / abs_alpha)
    values[~core] = np.exp(-0.5 * abs_alpha**2 - n * np.log(tail_ratio))

    step = float(grid[1] - grid[0])
    values = gaussian_filter1d(
        values,
        gauss_sigma / step,
        mode="constant",
        cval=0.0,
        truncate=8.0,
    )
    if gauss_mean:
        values = np.interp(grid - gauss_mean, grid, values, left=0.0, right=0.0)
    area = np.trapz(values, grid)
    if not np.isfinite(area) or area <= 0.0:
        raise RuntimeError(f"stable signal PDF has invalid area: {area}")
    return values / area


def pdf_metrics(grid: np.ndarray, values: np.ndarray) -> dict[str, float]:
    dx = np.diff(grid)
    cdf = np.concatenate(([0.0], np.cumsum(0.5 * (values[:-1] + values[1:]) * dx)))
    cdf /= cdf[-1]
    quantiles = {
        name: float(np.interp(target, cdf, grid))
        for name, target in (("q16", 0.16), ("median", 0.5), ("q84", 0.84))
    }
    mean = float(np.trapz(grid * values, grid))
    variance = float(np.trapz((grid - mean) ** 2 * values, grid))
    return {
        "mode_GeV": float(grid[np.argmax(values)]),
        "pdf_mean_GeV": mean,
        "pdf_stddev_GeV": np.sqrt(max(variance, 0.0)),
        **{f"{name}_GeV": value for name, value in quantiles.items()},
        "central68_width_GeV": quantiles["q84"] - quantiles["q16"],
    }


def current_mc_histogram(path: Path, edges: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    root_file = ROOT.TFile.Open(str(path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open signal tree: {path}")
    tree = root_file.Get("SSBMiniTree")
    if not tree:
        raise RuntimeError(f"SSBMiniTree is missing: {path}")
    arrays = ROOT.RDataFrame(tree).AsNumpy(["mllg", "Wpu"])
    values = np.asarray(arrays["mllg"], dtype=float)
    weights = np.asarray(arrays["Wpu"], dtype=float)
    counts, _ = np.histogram(values, bins=edges, weights=weights)
    sum_weights_squared, _ = np.histogram(values, bins=edges, weights=weights**2)
    errors = np.sqrt(sum_weights_squared)
    total = counts.sum()
    widths = np.diff(edges)
    root_file.Close()
    if not np.isfinite(total) or total <= 0:
        raise RuntimeError(f"invalid weighted signal-tree normalization: {total}")
    return counts / total / widths, errors / total / widths


def current_mc_counts(path: Path, edges: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    root_file = ROOT.TFile.Open(str(path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open signal tree: {path}")
    tree = root_file.Get("SSBMiniTree")
    if not tree:
        raise RuntimeError(f"SSBMiniTree is missing: {path}")
    arrays = ROOT.RDataFrame(tree).AsNumpy(["mllg", "Wpu"])
    values = np.asarray(arrays["mllg"], dtype=float)
    weights = np.asarray(arrays["Wpu"], dtype=float)
    counts, _ = np.histogram(values, bins=edges, weights=weights)
    sum_weights_squared, _ = np.histogram(values, bins=edges, weights=weights**2)
    root_file.Close()
    return counts, np.sqrt(sum_weights_squared)


def expected_bin_counts(
    grid: np.ndarray,
    density: np.ndarray,
    edges: np.ndarray,
    total: float,
) -> np.ndarray:
    increments = 0.5 * (density[:-1] + density[1:]) * np.diff(grid)
    cdf = np.concatenate(([0.0], np.cumsum(increments)))
    probabilities = np.diff(np.interp(edges, grid, cdf))
    probability_sum = probabilities.sum()
    if not np.isfinite(probability_sum) or probability_sum <= 0.0:
        raise RuntimeError(f"invalid PDF probability in diagnostic range: {probability_sum}")
    return total * probabilities / probability_sum


def binned_fit_quality(
    observed: np.ndarray,
    errors: np.ndarray,
    expected: np.ndarray,
    n_parameters: int = 5,
) -> tuple[np.ndarray, float, int]:
    valid = np.isfinite(errors) & (errors > 0.0) & np.isfinite(expected)
    pulls = np.full_like(observed, np.nan, dtype=float)
    pulls[valid] = (observed[valid] - expected[valid]) / errors[valid]
    chi2 = float(np.sum(pulls[valid] ** 2))
    ndf = max(int(np.count_nonzero(valid)) - n_parameters, 1)
    return pulls, chi2, ndf


def parameter_values(workspace) -> dict[str, float]:
    values = {}
    for name in PARAMETERS:
        argument = workspace.arg(name)
        values[name] = float(argument.getVal()) if argument else float("nan")
    return values


def fit_range(fit_results: Path, mass: int) -> tuple[float, float]:
    for line in fit_results.read_text().splitlines():
        fields = line.split()
        if fields and int(fields[0]) == mass:
            return float(fields[1]), float(fields[2])
    raise RuntimeError(f"mass {mass} is missing from {fit_results}")


def plot_mass(
    mass: int,
    curves: dict[str, dict[str, np.ndarray]],
    output_prefix: Path,
) -> None:
    plt.style.use(hep.style.CMS)
    fig = plt.figure(figsize=(13.2, 9.2))
    outer = fig.add_gridspec(2, 2, hspace=0.32, wspace=0.24)
    for panel, label in enumerate(CHANNELS):
        row, column = divmod(panel, 2)
        inner = outer[row, column].subgridspec(2, 1, height_ratios=(3.2, 1), hspace=0.06)
        top = fig.add_subplot(inner[0])
        ratio = fig.add_subplot(inner[1], sharex=top)
        data = curves[label]
        x = data["x"]
        old = data["legacy"]
        final = data["final"]
        centers = data["mc_centers"]
        mc = data["mc"]
        mc_error = data["mc_error"]

        top.plot(
            x,
            old,
            color="#4C78A8",
            linewidth=2.0,
            label="Legacy nominal PDF (stable evaluation)",
        )
        top.plot(
            x,
            final,
            color="#D1495B",
            linewidth=2.0,
            label="Final nominal PDF (stable evaluation)",
        )
        top.errorbar(
            centers,
            mc,
            yerr=mc_error,
            fmt="o",
            markersize=3.0,
            linewidth=0.8,
            color="#333333",
            label="Current recovered signal MC",
        )
        top.set_title(label, fontsize=18)
        top.set_ylabel("Unit-normalized density")
        top.set_ylim(bottom=0)
        top.grid(axis="y", alpha=0.22)

        support = old > old.max() * 1e-4
        pdf_ratio = np.full_like(final, np.nan)
        pdf_ratio[support] = final[support] / old[support]
        ratio.plot(x, pdf_ratio, color="#D1495B", linewidth=1.6)
        ratio.axhline(1.0, color="#333333", linewidth=1.0)
        ratio.set_ylim(0, min(4.0, max(2.0, float(np.nanpercentile(pdf_ratio, 98)) * 1.1)))
        ratio.set_ylabel("Final / legacy", fontsize=12)
        ratio.set_xlabel(r"$M_{\ell\ell\gamma}$ [GeV]")
        ratio.grid(axis="y", alpha=0.22)
        plt.setp(top.get_xticklabels(), visible=False)

        if panel == 0:
            hep.cms.label(data=False, ax=top)
            top.legend(frameon=False, fontsize=11)

    fig.suptitle(f"Nominal signal PDF comparison, $m_{{\ell^*}}={mass}$ GeV", y=0.995)
    fig.savefig(output_prefix.with_suffix(".png"), dpi=200, bbox_inches="tight")
    fig.savefig(output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def plot_fit_quality(
    mass: int,
    diagnostics: dict[str, dict[str, np.ndarray]],
    output_prefix: Path,
) -> None:
    plt.style.use(hep.style.CMS)
    fig = plt.figure(figsize=(13.2, 9.5))
    outer = fig.add_gridspec(2, 2, hspace=0.34, wspace=0.25)
    for panel, label in enumerate(CHANNELS):
        row, column = divmod(panel, 2)
        inner = outer[row, column].subgridspec(2, 1, height_ratios=(3.0, 1), hspace=0.05)
        top = fig.add_subplot(inner[0])
        pull_axis = fig.add_subplot(inner[1], sharex=top)
        data = diagnostics[label]
        centers = data["centers"]
        widths = np.diff(data["edges"])
        total = float(data["observed"].sum())
        observed_density = data["observed"] / total / widths
        error_density = data["errors"] / total / widths
        legacy_density = data["legacy_expected"] / total / widths
        final_density = data["final_expected"] / total / widths
        legacy_label = "Legacy: chi2/ndf={:.2f}".format(data["legacy_chi2_ndf"])
        final_label = "Final: chi2/ndf={:.2f}".format(data["final_chi2_ndf"])

        top.errorbar(
            centers,
            observed_density,
            yerr=error_density,
            fmt="o",
            markersize=3.2,
            linewidth=0.8,
            color="#222222",
            label="Current recovered signal MC",
        )
        top.step(
            data["edges"],
            np.r_[legacy_density, legacy_density[-1]],
            where="post",
            color="#4C78A8",
            linewidth=1.8,
            linestyle="--",
            label=legacy_label,
        )
        top.step(
            data["edges"],
            np.r_[final_density, final_density[-1]],
            where="post",
            color="#D1495B",
            linewidth=2.0,
            label=final_label,
        )
        upper = max(
            float(np.max(observed_density + error_density)),
            float(np.max(legacy_density)),
            float(np.max(final_density)),
        )
        top.set_ylim(0.0, upper * 1.18)
        top.yaxis.set_major_formatter(FormatStrFormatter("%.4f"))
        top.set_title(label, fontsize=17)
        top.set_ylabel("Unit-normalized density")
        top.grid(axis="y", alpha=0.22)
        top.legend(frameon=False, fontsize=9.5, loc="upper right")

        pull_axis.axhspan(-2.0, 2.0, color="#DDDDDD", alpha=0.45)
        pull_axis.axhline(0.0, color="#333333", linewidth=1.0)
        pull_axis.plot(
            centers,
            data["legacy_pull"],
            "o",
            color="#4C78A8",
            markersize=3.0,
            label="Legacy",
        )
        pull_axis.plot(
            centers,
            data["final_pull"],
            "s",
            color="#D1495B",
            markersize=2.8,
            label="Final",
        )
        pull_axis.set_ylim(-5.0, 5.0)
        pull_axis.set_ylabel("Pull", fontsize=12)
        pull_axis.set_xlabel("M(llgamma) [GeV]")
        pull_axis.grid(axis="y", alpha=0.22)
        plt.setp(top.get_xticklabels(), visible=False)
        if panel == 0:
            hep.cms.label(data=False, ax=top)

    fig.suptitle(
        f"Signal-fit quality against current recovered MC, m(l*)={mass} GeV\n"
        f"Weighted binned diagnostic up to {FIT_QUALITY_MAX_GEV:g} GeV; five shape parameters",
        y=1.01,
        fontsize=17,
    )
    fig.savefig(output_prefix.with_suffix(".png"), dpi=200, bbox_inches="tight")
    fig.savefig(output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    tools_dir = Path(__file__).resolve().parents[1]
    production = tools_dir / "limit" / "AN260710_limit_20260710"
    parser.add_argument(
        "--legacy-workspace-base",
        type=Path,
        default=Path(
            "/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/"
            "230621_limit_updates"
        ),
    )
    parser.add_argument(
        "--final-workspace-base",
        type=Path,
        default=production / "shape_workspaces_v4",
    )
    parser.add_argument(
        "--signal-tree-base",
        type=Path,
        default=Path(
            "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
            "Analysis_SignalTree/output"
        ),
    )
    parser.add_argument(
        "--legacy-fit-result-base",
        type=Path,
        default=Path("/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit"),
    )
    parser.add_argument(
        "--final-fit-result-base",
        type=Path,
        default=tools_dir / "sigfit" / "AN_260710_sigfit_final" / "fit_results",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=production / "legacy_v4_ab" / "summary" / "signal_shapes",
    )
    parser.add_argument("--masses", type=parse_masses, default=(250, 500, 750, 1000))
    args = parser.parse_args()

    ROOT.gROOT.SetBatch(True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for mass in args.masses:
        plot_min = 250.0
        plot_max = 2200.0 if mass == 250 else 2800.0
        full_grid = np.linspace(250.0, 9000.0, 8751)
        plot_grid = np.linspace(plot_min, plot_max, 1600)
        edges = np.linspace(plot_min, plot_max, 56)
        curves = {}
        diagnostics = {}
        for label, (year, channel, tag, star) in CHANNELS.items():
            workspace_name = f"workspace{str(year)[2:]}{tag}{mass}.root"
            paths = {
                "legacy": args.legacy_workspace_base / f"{year}{tag}" / workspace_name,
                "final": args.final_workspace_base / f"{year}{tag}" / workspace_name,
            }
            signal_tree = args.signal_tree_base / (
                f"Official20{str(year)[2:]}UL{star}_m{mass}.root"
            )
            final_fit_result = args.final_fit_result_base / (
                f"AN_260710rangefix_finalmllg{str(year)[2:]}{star}fitResult.txt"
            )
            quality_min, quality_max = fit_range(final_fit_result, mass)
            quality_max = min(quality_max, FIT_QUALITY_MAX_GEV)
            quality_edges = np.linspace(quality_min, quality_max, 51)
            quality_observed, quality_errors = current_mc_counts(signal_tree, quality_edges)
            quality_models = {}
            evaluated = {}
            for model, path in paths.items():
                root_file, workspace, observable, signal = open_signal(path)
                params = parameter_values(workspace)
                full_values = stable_signal_pdf(full_grid, params)
                plot_values = np.interp(plot_grid, full_grid, full_values)
                plot_values /= np.trapz(plot_values, plot_grid)
                direct_values = evaluate_pdf(observable, signal, full_grid)
                direct_area = float(np.trapz(direct_values, full_grid))
                direct_ok = bool(np.isfinite(direct_area) and direct_area > 0.0)
                if direct_ok:
                    direct_values /= direct_area
                    direct_delta = float(np.max(np.abs(direct_values - full_values)))
                else:
                    direct_delta = float("nan")
                quality_density = direct_values if direct_ok else full_values
                metrics = pdf_metrics(full_grid, full_values)
                quality_expected = expected_bin_counts(
                    full_grid,
                    quality_density,
                    quality_edges,
                    float(quality_observed.sum()),
                )
                quality_pull, quality_chi2, quality_ndf = binned_fit_quality(
                    quality_observed,
                    quality_errors,
                    quality_expected,
                )
                quality_models[model] = {
                    "expected": quality_expected,
                    "pull": quality_pull,
                    "chi2": quality_chi2,
                    "ndf": quality_ndf,
                }
                if model == "legacy":
                    fit_result = args.legacy_fit_result_base / (
                        f"230220mllg{str(year)[2:]}{star}fitResult.txt"
                    )
                else:
                    fit_result = args.final_fit_result_base / (
                        f"AN_260710rangefix_finalmllg{str(year)[2:]}{star}fitResult.txt"
                    )
                range_min, range_max = fit_range(fit_result, mass)
                rows.append(
                    {
                        "year_channel": label,
                        "channel": channel,
                        "mass_GeV": mass,
                        "model": model,
                        "fit_range_min_GeV": range_min,
                        "fit_range_max_GeV": range_max,
                        "workspace_pdf_status": "ok" if direct_ok else "invalid_zero",
                        "workspace_pdf_grid_area": direct_area,
                        "stable_vs_workspace_max_abs_density": direct_delta,
                        "diagnostic_range_min_GeV": quality_min,
                        "diagnostic_range_max_GeV": quality_max,
                        "diagnostic_chi2": quality_chi2,
                        "diagnostic_ndf": quality_ndf,
                        "diagnostic_chi2_ndf": quality_chi2 / quality_ndf,
                        **{f"parameter_{name}": value for name, value in params.items()},
                        **metrics,
                        "workspace": str(path.resolve()),
                        "fit_result": str(fit_result.resolve()),
                    }
                )
                evaluated[model] = plot_values
                root_file.Close()

            mc, mc_error = current_mc_histogram(signal_tree, edges)
            curves[label] = {
                "x": plot_grid,
                "legacy": evaluated["legacy"],
                "final": evaluated["final"],
                "mc_centers": 0.5 * (edges[:-1] + edges[1:]),
                "mc": mc,
                "mc_error": mc_error,
            }
            diagnostics[label] = {
                "edges": quality_edges,
                "centers": 0.5 * (quality_edges[:-1] + quality_edges[1:]),
                "observed": quality_observed,
                "errors": quality_errors,
                "legacy_expected": quality_models["legacy"]["expected"],
                "final_expected": quality_models["final"]["expected"],
                "legacy_pull": quality_models["legacy"]["pull"],
                "final_pull": quality_models["final"]["pull"],
                "legacy_chi2_ndf": (
                    quality_models["legacy"]["chi2"] / quality_models["legacy"]["ndf"]
                ),
                "final_chi2_ndf": (
                    quality_models["final"]["chi2"] / quality_models["final"]["ndf"]
                ),
            }

        plot_mass(
            mass,
            curves,
            args.output_dir / f"signal_pdf_legacy_vs_final_m{mass}",
        )
        plot_fit_quality(
            mass,
            diagnostics,
            args.output_dir / f"signal_fit_quality_legacy_vs_final_m{mass}",
        )

    csv_path = args.output_dir / "signal_pdf_legacy_vs_final_metrics.csv"
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {csv_path} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
