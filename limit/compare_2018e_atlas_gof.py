#!/usr/bin/env python3
"""Compare binned 2018e Atlas GOF for the current and candidate curvature ranges."""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import replace
from pathlib import Path

from rebuild_dimensionless_background_workspaces import (
    DEFAULT_PRODUCTION,
    background_model_specs,
    import_root,
    make_pdf,
)
from scan_2018e_atlas2_profile import floating_parameter, run_unconditional_fit


DEFAULT_OUTPUT = DEFAULT_PRODUCTION / "atlas2_gof_2018e_m1000"


def logarithmic_edges(lower: float, upper: float, bins: int) -> list[float]:
    ratio = (upper / lower) ** (1.0 / bins)
    return [lower * ratio**index for index in range(bins + 1)]


def observed_counts(data, observable: str, edges: list[float]) -> list[int]:
    counts = [0] * (len(edges) - 1)
    for index in range(data.numEntries()):
        row = data.get(index)
        value = float(row.getRealValue(observable))
        if value < edges[0] or value > edges[-1]:
            continue
        bin_index = min(
            int(math.log(value / edges[0]) / math.log(edges[-1] / edges[0]) * len(counts)),
            len(counts) - 1,
        )
        counts[bin_index] += int(round(float(data.weight())))
    return counts


def expected_counts(ROOT, pdf, obs, edges: list[float], total: int, label: str) -> list[float]:
    obs_set = ROOT.RooArgSet(obs)
    probabilities = []
    for index, (lower, upper) in enumerate(zip(edges[:-1], edges[1:])):
        range_name = f"gof_{label}_{index}"
        obs.setRange(range_name, lower, upper)
        integral = pdf.createIntegral(
            obs_set,
            ROOT.RooFit.NormSet(obs_set),
            ROOT.RooFit.Range(range_name),
        )
        probabilities.append(float(integral.getVal()))
    normalization = sum(probabilities)
    if not math.isfinite(normalization) or normalization <= 0.0:
        raise RuntimeError(f"invalid PDF bin normalization for {label}")
    return [total * probability / normalization for probability in probabilities]


def poisson_deviance(observed: list[int], expected: list[float]) -> float:
    value = 0.0
    for count, prediction in zip(observed, expected):
        if prediction <= 0.0:
            return math.inf
        term = prediction - count
        if count > 0:
            term += count * math.log(count / prediction)
        value += 2.0 * term
    return value


def pearson_statistic(observed: list[int], expected: list[float]) -> float:
    return sum((count - prediction) ** 2 / prediction for count, prediction in zip(observed, expected))


def tail_residual(observed: list[int], expected: list[float], edges: list[float], threshold: float):
    indices = [index for index, lower in enumerate(edges[:-1]) if lower >= threshold]
    observed_tail = sum(observed[index] for index in indices)
    expected_tail = sum(expected[index] for index in indices)
    residual = (observed_tail - expected_tail) / math.sqrt(expected_tail) if expected_tail > 0.0 else math.nan
    return observed_tail, expected_tail, residual


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def plot_comparison(path: Path, edges, observed, predictions: dict[str, list[float]]) -> None:
    import matplotlib.pyplot as plt

    centers = [math.sqrt(lower * upper) for lower, upper in zip(edges[:-1], edges[1:])]
    widths = [upper - lower for lower, upper in zip(edges[:-1], edges[1:])]
    fig, (upper_ax, lower_ax) = plt.subplots(
        2,
        1,
        figsize=(7.0, 6.2),
        sharex=True,
        layout="constrained",
        gridspec_kw={"height_ratios": [3.0, 1.2], "hspace": 0.06},
    )
    upper_ax.errorbar(
        centers,
        observed,
        xerr=[width / 2.0 for width in widths],
        yerr=[math.sqrt(count) for count in observed],
        fmt="o",
        color="black",
        markersize=3.5,
        linewidth=0.8,
        label="2018e data",
    )
    colors = {"current": "#1f77b4", "candidate": "#d62728"}
    for label, values in predictions.items():
        upper_ax.stairs(values, edges, linewidth=1.4, color=colors[label], label=label)
        pulls = [
            (count - prediction) / math.sqrt(prediction)
            for count, prediction in zip(observed, values)
        ]
        lower_ax.plot(centers, pulls, marker="o", markersize=2.8, linewidth=0.9, color=colors[label])
    upper_ax.set_xscale("log")
    upper_ax.set_yscale("log")
    upper_ax.set_ylabel("Events / log bin")
    upper_ax.set_title("2018e Atlas GOF comparison, M1000 workspace")
    upper_ax.legend(frameon=False)
    upper_ax.grid(alpha=0.2)
    lower_ax.axhline(0.0, color="black", linewidth=0.8)
    lower_ax.axhline(2.0, color="gray", linestyle=":", linewidth=0.8)
    lower_ax.axhline(-2.0, color="gray", linestyle=":", linewidth=0.8)
    lower_ax.set_xlabel(r"$M_{ee\gamma}$ (GeV)")
    lower_ax.set_ylabel(r"$(N-\mu)/\sqrt{\mu}$")
    lower_ax.set_ylim(-4.5, 4.5)
    lower_ax.grid(alpha=0.2)
    fig.savefig(path)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mass", type=int, default=1000)
    parser.add_argument("--bins", type=int, default=30)
    parser.add_argument("--strategy", type=int, choices=(0, 1, 2), default=1)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if args.mass <= 0 or args.bins < 5:
        parser.error("mass must be positive and bins must be at least 5")

    source = args.input or (
        DEFAULT_PRODUCTION / "shape_workspaces_v5" / "2018e" / f"workspace18e{args.mass}.root"
    )
    ROOT = import_root()
    handle = ROOT.TFile.Open(str(source), "READ")
    workspace = handle.Get("workspace") if handle else None
    if not workspace:
        raise RuntimeError(f"missing RooWorkspace 'workspace': {source}")
    data = workspace.data("data")
    obs = workspace.var("mllg") or workspace.var("Mllg")
    if not data or not obs:
        raise RuntimeError(f"missing data or observable: {source}")

    lower = max(250.0, float(obs.getMin()))
    upper = min(9000.0, float(obs.getMax()))
    edges = logarithmic_edges(lower, upper, args.bins)
    observed = observed_counts(data, obs.GetName(), edges)
    total = sum(observed)
    if total <= 0:
        raise RuntimeError("no observed data in the GOF range")

    base_atlas = next(
        spec for spec in background_model_specs(args.mass, obs.GetName()) if spec.name == "atlas"
    )
    fit_rows = []
    bin_rows = []
    predictions = {}
    keepalive = []
    for label, atlas2_lower in (("current", 0.2), ("candidate", -0.2)):
        parameters_spec = tuple(
            replace(parameter, initial=max(atlas2_lower, 0.0), minimum=atlas2_lower, maximum=1.8)
            if parameter.base_name == "atlas_2"
            else parameter
            for parameter in base_atlas.parameters
        )
        spec = replace(base_atlas, parameters=parameters_spec)
        pdf, parameters, _ = make_pdf(ROOT, obs, spec, f"2018_eeg_{label}")
        atlas1 = floating_parameter(parameters, spec.parameters, "atlas_1")
        atlas2 = floating_parameter(parameters, spec.parameters, "atlas_2")
        nll = pdf.createNLL(data, ROOT.RooFit.Offset(True), ROOT.RooFit.Optimize(2))
        row = run_unconditional_fit(
            ROOT,
            nll,
            atlas1,
            atlas2,
            atlas2_lower,
            1.8,
            next(parameter.initial for parameter in spec.parameters if parameter.base_name == "atlas_1"),
            max(atlas2_lower, 0.0),
            args.strategy,
        )
        expected = expected_counts(ROOT, pdf, obs, edges, total, label)
        predictions[label] = expected
        deviance = poisson_deviance(observed, expected)
        pearson = pearson_statistic(observed, expected)
        dof = args.bins - 1 - 2
        tail_columns = {}
        for threshold in (1000.0, 2000.0, 4000.0):
            tail_obs, tail_exp, residual = tail_residual(observed, expected, edges, threshold)
            key = int(threshold)
            tail_columns[f"tail_obs_ge{key}"] = tail_obs
            tail_columns[f"tail_exp_ge{key}"] = tail_exp
            tail_columns[f"tail_residual_ge{key}"] = residual
        fit_rows.append(
            {
                "model": label,
                "atlas2_lower": atlas2_lower,
                "atlas2_upper": 1.8,
                "atlas_1": row["atlas_1"],
                "atlas_2": row["atlas_2"],
                "fit_status": row["status"],
                "cov_qual": row["cov_qual"],
                "edm": row["edm"],
                "unbinned_nll": row["nll"],
                "poisson_deviance": deviance,
                "pearson": pearson,
                "dof": dof,
                "asymptotic_p_deviance": float(ROOT.TMath.Prob(deviance, dof)),
                "asymptotic_p_pearson": float(ROOT.TMath.Prob(pearson, dof)),
                "bins_expected_lt5": sum(value < 5.0 for value in expected),
                "min_expected": min(expected),
                **tail_columns,
            }
        )
        for index, (bin_lower, bin_upper, count, prediction) in enumerate(
            zip(edges[:-1], edges[1:], observed, expected)
        ):
            bin_rows.append(
                {
                    "model": label,
                    "bin": index,
                    "lower": bin_lower,
                    "upper": bin_upper,
                    "observed": count,
                    "expected": prediction,
                    "pull": (count - prediction) / math.sqrt(prediction),
                }
            )
        keepalive.extend([pdf, *parameters, nll])

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "atlas_gof_summary.tsv"
    bins_path = args.output_dir / "atlas_gof_bins.tsv"
    plot_path = args.output_dir / "atlas_gof_comparison.pdf"
    write_tsv(summary_path, fit_rows)
    write_tsv(bins_path, bin_rows)
    plot_comparison(plot_path, edges, observed, predictions)

    for row in fit_rows:
        print(
            f"{row['model']}: atlas_2={float(row['atlas_2']):.6g}, "
            f"D={float(row['poisson_deviance']):.4f}/{row['dof']} "
            f"(p={float(row['asymptotic_p_deviance']):.4f}), "
            f"Pearson={float(row['pearson']):.4f} "
            f"(p={float(row['asymptotic_p_pearson']):.4f}), "
            f"sparse_bins={row['bins_expected_lt5']}"
        )
    print(f"Wrote {summary_path}")
    print(f"Wrote {bins_path}")
    print(f"Wrote {plot_path}")
    handle.Close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
