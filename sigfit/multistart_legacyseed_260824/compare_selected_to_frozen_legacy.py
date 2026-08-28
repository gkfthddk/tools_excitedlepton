#!/usr/bin/env python3
"""Compare a selected signal fit directly with the frozen legacy PDF."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import ROOT


LABELS = ("17Estar", "17Mustar", "18Estar", "18Mustar")
LEGACY_DIR = Path("/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit")
TREE_DIR = Path(
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output"
)


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def read_legacy(label: str) -> dict[int, dict[str, float]]:
    path = LEGACY_DIR / f"230220mllg{label}fitResult.txt"
    rows: dict[int, dict[str, float]] = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        if not fields:
            continue
        if len(fields) != 13:
            raise RuntimeError(f"{path}: expected 13 columns, got {len(fields)}")
        values = [float(value) for value in fields]
        mass = int(values[0])
        rows[mass] = {
            "n": values[3],
            "mean": values[5],
            "sigma": values[7],
            "alpha": values[9],
            "Gauss-mean": 0.0,
            "Gsigma": values[11],
        }
    return rows


def load_events(label: str, mass: int) -> tuple[np.ndarray, np.ndarray]:
    year, channel = label[:2], label[2:]
    path = TREE_DIR / f"Official20{year}UL{channel}_m{mass}.root"
    root_file = ROOT.TFile.Open(str(path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {path}")
    tree = root_file.Get("SSBMiniTree")
    arrays = ROOT.RDataFrame(tree).AsNumpy(["mllg", "Wpu"])
    values = np.asarray(arrays["mllg"], dtype=float)
    weights = np.asarray(arrays["Wpu"], dtype=float)
    root_file.Close()
    if np.any(weights < 0.0):
        raise RuntimeError(f"negative signal weight in {path}")
    return values, weights


def roofit_pdf_and_nll(tree_path, parameters, fit_min, fit_max, edges, suffix):
    root_file = ROOT.TFile.Open(str(tree_path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {tree_path}")
    tree = root_file.Get("SSBMiniTree")
    mllg = ROOT.RooRealVar("mllg", "mllg", fit_min - 500.0, fit_max + 1000.0)
    mllg.setBins(8192, "cache")
    mllg.setRange("fitRange", fit_min, fit_max)
    weight = ROOT.RooRealVar("Wpu", "Wpu", -10.0, 10.0)
    data = ROOT.RooDataSet(
        f"data_{suffix}", f"data_{suffix}", ROOT.RooArgSet(mllg, weight),
        ROOT.RooFit.WeightVar(weight), ROOT.RooFit.Import(tree),
    )
    mean = ROOT.RooRealVar(f"mean_{suffix}", "mean", parameters["mean"])
    sigma = ROOT.RooRealVar(f"sigma_{suffix}", "sigma", parameters["sigma"])
    alpha = ROOT.RooRealVar(f"alpha_{suffix}", "alpha", parameters["alpha"])
    n = ROOT.RooRealVar(f"n_{suffix}", "n", parameters["n"])
    gauss_mean = ROOT.RooRealVar(f"gm_{suffix}", "Gauss-mean", 0.0)
    gauss_sigma = ROOT.RooRealVar(
        f"gs_{suffix}", "Gsigma", parameters["Gsigma"], 1.0e-6,
        max(fit_max - fit_min, parameters["Gsigma"] * 2.0),
    )
    for parameter in (mean, sigma, alpha, n, gauss_mean, gauss_sigma):
        parameter.setConstant(True)
    formula = (
        "exp(((@0-@1)/@2<=-@3)"
        " ? -0.5*pow((@0-@1)/@2,2)"
        " : -0.5*pow(@3,2)-@4*log((@4/(-@3)+@3+(@0-@1)/@2)"
        "/(@4/(-@3))))"
    )
    cb = ROOT.RooGenericPdf(
        f"cb_{suffix}", "log-stable one-sided CB", formula,
        ROOT.RooArgList(mllg, mean, sigma, alpha, n),
    )
    gaussian = ROOT.RooGaussian(
        f"gauss_{suffix}", f"gauss_{suffix}", mllg, gauss_mean, gauss_sigma
    )
    model = ROOT.RooFFTConvPdf(
        f"model_{suffix}", f"model_{suffix}", mllg, cb, gaussian
    )
    model.setBufferFraction(0.25)
    nll_object = model.createNLL(data, ROOT.RooFit.Range("fitRange"))
    nll = float(nll_object.getVal())

    norm_set = ROOT.RooArgSet(mllg)
    # Integrate each plotting bin through RooFit. Sampling RooFFTConvPdf with
    # repeated getVal() calls can expose cache interpolation artifacts that are
    # absent from fitTo(), RooPlot, and the actual binned integral.
    probabilities = np.empty(len(edges) - 1)
    for index, (low, high) in enumerate(zip(edges[:-1], edges[1:])):
        range_name = f"plot_bin_{suffix}_{index}"
        mllg.setRange(range_name, float(low), float(high))
        integral = model.createIntegral(
            norm_set,
            ROOT.RooFit.NormSet(norm_set),
            ROOT.RooFit.Range(range_name),
        )
        probabilities[index] = float(integral.getVal())
    probability_sum = float(probabilities.sum())
    if (
        not np.all(np.isfinite(probabilities))
        or np.any(probabilities < 0.0)
        or not np.isfinite(probability_sum)
        or probability_sum <= 0.0
    ):
        raise RuntimeError(f"invalid RooFit bin probabilities for {suffix}")
    probabilities /= probability_sum
    root_file.Close()
    return probabilities, nll


def weighted_quantile(values, weights, quantile):
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])
    return float(np.interp(quantile * cumulative[-1], cumulative, values[order]))


def residual_metrics(observed, errors, expected, centers, mode, q84):
    valid = np.isfinite(errors) & (errors > 0.0) & np.isfinite(expected)
    pulls = np.full_like(observed, np.nan, dtype=float)
    pulls[valid] = (observed[valid] - expected[valid]) / errors[valid]
    regions = {
        "full": np.ones_like(valid, dtype=bool),
        "low": centers < mode,
        "shoulder": (centers >= mode) & (centers <= q84),
        "far_tail": centers > q84,
        "high_total": centers >= mode,
    }
    metrics = {}
    for name, mask in regions.items():
        chosen = valid & mask
        metrics[f"{name}_mean_pull2"] = float(np.mean(pulls[chosen] ** 2))
    return pulls, metrics


def make_mass_plot(label, mass, edges, observed, errors, legacy_expected,
                   new_expected, legacy_pull, new_pull, output):
    centers = 0.5 * (edges[:-1] + edges[1:])
    widths = np.diff(edges)
    total = observed.sum()
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(9, 8), sharex=True,
        gridspec_kw={"height_ratios": (3.2, 1), "hspace": 0.05},
    )
    top.errorbar(
        centers, observed / total / widths, yerr=errors / total / widths,
        fmt="o", ms=3.5, color="#222222", label="Signal MC",
    )
    top.stairs(
        legacy_expected / total / widths, edges, color="#477fb3", lw=1.8,
        linestyle="--", label="Frozen legacy PDF",
    )
    top.stairs(
        new_expected / total / widths, edges, color="#c9475b", lw=2.0,
        label="New constrained fit",
    )
    top.set_ylabel("Unit-normalized density")
    top.set_title(f"{label}, M*={mass} GeV")
    top.grid(axis="y", alpha=0.25)
    top.legend(frameon=False)
    bottom.axhspan(-2.0, 2.0, color="#dddddd", alpha=0.5)
    bottom.axhline(0.0, color="#333333", lw=1)
    bottom.plot(centers, legacy_pull, "o", ms=3, color="#477fb3", label="Legacy")
    bottom.plot(centers, new_pull, "s", ms=3, color="#c9475b", label="New")
    bottom.set_ylim(-5, 5)
    bottom.set_ylabel("Pull")
    bottom.set_xlabel("M(llgamma) [GeV]")
    bottom.grid(axis="y", alpha=0.25)
    fig.savefig(output.with_suffix(".png"), dpi=160, bbox_inches="tight")
    fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def make_scan_plot(label, rows, output):
    masses = np.asarray([int(row["mass_GeV"]) for row in rows])
    delta_nll = np.asarray([float(row["legacy_minus_new_nll"]) for row in rows])
    full_ratio = np.asarray([float(row["new_over_legacy_full_pull2"]) for row in rows])
    shoulder_ratio = np.asarray(
        [float(row["new_over_legacy_shoulder_pull2"]) for row in rows]
    )
    tail_ratio = np.asarray(
        [float(row["new_over_legacy_far_tail_pull2"]) for row in rows]
    )
    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True, constrained_layout=True)
    axes[0].axhline(0.0, color="#333333", lw=1)
    axes[0].plot(masses, delta_nll, "o-", color="#c9475b", ms=4)
    axes[0].set_ylabel("Frozen legacy - new NLL")
    axes[0].set_title(f"{label}: direct frozen-legacy comparison")
    axes[0].grid(alpha=0.25)
    axes[1].axhline(1.0, color="#333333", lw=1)
    axes[1].plot(masses, full_ratio, "o-", label="Full", color="#c9475b", ms=4)
    axes[1].plot(masses, shoulder_ratio, "s-", label="Shoulder", color="#477fb3", ms=4)
    axes[1].plot(masses, tail_ratio, "^-", label="Far tail", color="#4b9560", ms=4)
    axes[1].set_ylabel("New / frozen legacy mean pull^2")
    axes[1].set_xlabel("M* [GeV]")
    axes[1].grid(alpha=0.25)
    axes[1].legend(frameon=False, ncol=3)
    fig.savefig(output.with_suffix(".png"), dpi=160)
    fig.savefig(output.with_suffix(".pdf"))
    plt.close(fig)


def make_parameter_plot(label, rows, legacy, output):
    masses = np.asarray([int(row["mass_GeV"]) for row in rows])
    panels = (
        ("mean", "CB mean [GeV]", "mean_error"),
        ("sigma", "CB width [GeV]", "sigma_error"),
        ("Gsigma", "Gaussian width [GeV]", "Gsigma_error"),
        ("alpha", "Tail alpha (fixed)", None),
        ("n", "Tail n (fixed)", None),
    )
    selected_sources = np.asarray([row["selected_seed"] for row in rows])
    final_source = selected_sources == "final"
    legacy_source = selected_sources == "legacy"
    fig, axes = plt.subplots(3, 2, figsize=(12, 12), constrained_layout=True)
    for axis, (field, ylabel, error_field) in zip(axes.flat, panels):
        old = [legacy[mass][field if field != "Gsigma" else "Gsigma"] for mass in masses]
        new = np.asarray([float(row[field]) for row in rows])
        axis.plot(masses, old, "o--", color="#477fb3", ms=4, label="Frozen legacy")
        axis.plot(masses, new, "-", color="#c9475b", lw=1.2)
        if error_field:
            errors = [float(row[error_field]) for row in rows]
            axis.errorbar(
                masses, new, yerr=errors, fmt="none", ecolor="#c9475b",
                elinewidth=1.0, capsize=0,
            )
        axis.scatter(
            masses[final_source], new[final_source], marker="o", s=24,
            color="#c9475b", label="New fit: 260710 tail",
        )
        axis.scatter(
            masses[legacy_source], new[legacy_source], marker="s", s=30,
            facecolors="white", edgecolors="#c9475b", linewidths=1.2,
            label="New fit: legacy tail",
        )
        axis.set_xlabel("M* [GeV]")
        axis.set_ylabel(ylabel)
        axis.grid(alpha=0.25)
    axes.flat[-1].axis("off")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    axes.flat[-1].legend(handles, labels, loc="center", frameon=False)
    fig.suptitle(f"{label}: signal-fit parameter comparison")
    fig.savefig(output.with_suffix(".png"), dpi=160)
    fig.savefig(output.with_suffix(".pdf"))
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate_dir", type=Path)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    output_dir = args.output_dir or args.candidate_dir / "frozen_legacy_comparison_roofit"
    if output_dir.exists():
        raise RuntimeError(f"output directory already exists: {output_dir}")
    output_dir.mkdir(parents=True)
    mass_plot_dir = output_dir / "mass_plots"
    scan_plot_dir = output_dir / "scan_plots"
    parameter_plot_dir = output_dir / "parameter_plots"
    mass_plot_dir.mkdir()
    scan_plot_dir.mkdir()
    parameter_plot_dir.mkdir()

    selected = read_tsv(args.candidate_dir / "selected_fit_manifest.tsv")
    if len(selected) != 88:
        raise RuntimeError(f"expected 88 selected rows, found {len(selected)}")

    output_rows: list[dict[str, object]] = []
    for label in LABELS:
        legacy = read_legacy(label)
        label_rows = sorted(
            (row for row in selected if row["year_channel"] == label),
            key=lambda row: int(row["mass_GeV"]),
        )
        for row in label_rows:
            mass = int(row["mass_GeV"])
            fit_min = float(row["fit_min_GeV"])
            fit_max = float(row["fit_max_GeV"])
            values, weights = load_events(label, mass)
            chosen = (values >= fit_min) & (values <= fit_max) & np.isfinite(weights)
            values = values[chosen]
            weights = weights[chosen]
            new_parameters = {
                "mean": float(row["mean"]),
                "sigma": float(row["sigma"]),
                "alpha": float(row["alpha"]),
                "n": float(row["n"]),
                "Gauss-mean": 0.0,
                "Gsigma": float(row["Gsigma"]),
            }
            legacy_parameters = legacy[mass]
            year, channel = label[:2], label[2:]
            tree_path = TREE_DIR / f"Official20{year}UL{channel}_m{mass}.root"
            edges = np.linspace(fit_min, fit_max, 51)
            new_probabilities, new_nll = roofit_pdf_and_nll(
                tree_path, new_parameters, fit_min, fit_max, edges,
                f"{label}_{mass}_new",
            )
            legacy_probabilities, legacy_nll = roofit_pdf_and_nll(
                tree_path, legacy_parameters, fit_min, fit_max, edges,
                f"{label}_{mass}_legacy",
            )

            centers = 0.5 * (edges[:-1] + edges[1:])
            observed, _ = np.histogram(values, bins=edges, weights=weights)
            sumw2, _ = np.histogram(values, bins=edges, weights=weights**2)
            errors = np.sqrt(sumw2)
            new_expected = float(observed.sum()) * new_probabilities
            legacy_expected = float(observed.sum()) * legacy_probabilities
            mode = float(centers[np.argmax(observed / np.diff(edges))])
            q84 = weighted_quantile(values, weights, 0.84)
            new_pull, new_metrics = residual_metrics(
                observed, errors, new_expected, centers, mode, q84
            )
            legacy_pull, legacy_metrics = residual_metrics(
                observed, errors, legacy_expected, centers, mode, q84
            )
            output_row: dict[str, object] = {
                "year_channel": label,
                "mass_GeV": mass,
                "fit_min_GeV": fit_min,
                "fit_max_GeV": fit_max,
                "num_entries": len(values),
                "sum_weights": float(weights.sum()),
                "new_nll": new_nll,
                "fit_result_nll": float(row["min_nll"]),
                "new_minus_fit_result_nll": new_nll - float(row["min_nll"]),
                "frozen_legacy_nll": legacy_nll,
                "legacy_minus_new_nll": legacy_nll - new_nll,
                "selected_tail": row["selected_seed"],
                "mode_bin_center_GeV": mode,
                "weighted_q84_GeV": q84,
            }
            for region in ("full", "low", "shoulder", "far_tail", "high_total"):
                new_value = new_metrics[f"{region}_mean_pull2"]
                legacy_value = legacy_metrics[f"{region}_mean_pull2"]
                output_row[f"new_{region}_mean_pull2"] = new_value
                output_row[f"legacy_{region}_mean_pull2"] = legacy_value
                output_row[f"new_over_legacy_{region}_pull2"] = new_value / legacy_value
            output_rows.append(output_row)
            make_mass_plot(
                label, mass, edges, observed, errors, legacy_expected,
                new_expected, legacy_pull, new_pull,
                mass_plot_dir / f"{label}_m{mass}_new_vs_frozen_legacy",
            )
        make_scan_plot(
            label,
            [row for row in output_rows if row["year_channel"] == label],
            scan_plot_dir / f"{label}_comparison_scan",
        )
        make_parameter_plot(
            label,
            label_rows,
            legacy,
            parameter_plot_dir / f"{label}_parameters_new_vs_legacy",
        )

    fields = list(output_rows[0])
    with (output_dir / "metrics.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(output_rows)

    nll_better = sum(float(row["legacy_minus_new_nll"]) > 0.0 for row in output_rows)
    full_better = sum(
        float(row["new_over_legacy_full_pull2"]) < 1.0 for row in output_rows
    )
    shoulder_better = sum(
        float(row["new_over_legacy_shoulder_pull2"]) < 1.0 for row in output_rows
    )
    summary = (
        f"mass points: {len(output_rows)}\n"
        f"new lower weighted NLL: {nll_better}/{len(output_rows)}\n"
        f"new lower full-range mean pull2: {full_better}/{len(output_rows)}\n"
        f"new lower shoulder mean pull2: {shoulder_better}/{len(output_rows)}\n"
        "NLL values use the same positive-weight MC, selected-fit range, and "
        "stable numerical PDF evaluation. Residual metrics use 50 equal bins "
        "and are diagnostic, not calibrated p-values.\n"
    )
    (output_dir / "summary.txt").write_text(summary)
    print(summary, end="")
    print(f"wrote {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
