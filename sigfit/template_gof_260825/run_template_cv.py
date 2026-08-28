#!/usr/bin/env python3
"""Cross-validate an adaptive weighted signal template against the nominal PDF."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import ROOT


TOOLS_DIR = Path(__file__).resolve().parents[2]
GOF_SCRIPT = TOOLS_DIR / "sigfit" / "nominal_gof_260825" / "run_nominal_signal_gof.py"


def load_gof_tools():
    spec = importlib.util.spec_from_file_location("nominal_gof_tools", GOF_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {GOF_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def weighted_quantile_edges(
    values: np.ndarray,
    weights: np.ndarray,
    fit_min: float,
    fit_max: float,
    bins: int,
) -> np.ndarray:
    order = np.argsort(values)
    sorted_values = values[order]
    sorted_weights = weights[order]
    cumulative = np.cumsum(sorted_weights)
    targets = np.linspace(0.0, cumulative[-1], bins + 1)
    edges = np.interp(targets, cumulative, sorted_values)
    edges[0] = fit_min
    edges[-1] = fit_max
    for index in range(1, len(edges)):
        if edges[index] <= edges[index - 1]:
            edges[index] = np.nextafter(edges[index - 1], np.inf)
    if edges[-2] >= fit_max:
        raise RuntimeError("adaptive template edges collapsed at the fit-range end")
    return edges


def effective_counts(sumw: np.ndarray, sumw2: np.ndarray) -> np.ndarray:
    result = np.zeros_like(sumw, dtype=float)
    valid = sumw2 > 0.0
    result[valid] = sumw[valid] ** 2 / sumw2[valid]
    return result


def pull_metrics(sumw: np.ndarray, sumw2: np.ndarray, expected: np.ndarray):
    pulls = (sumw - expected) / np.sqrt(sumw2)
    return {
        "pull_rms": float(np.sqrt(np.mean(pulls**2))),
        "max_abs_pull": float(np.max(np.abs(pulls))),
        "count_abs_pull_above3": int(np.count_nonzero(np.abs(pulls) > 3.0)),
    }


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def plot_folds(
    output_prefix: Path,
    label: str,
    mass: int,
    fold_rows: list[dict[str, object]],
) -> None:
    plt.style.use(hep.style.CMS)
    folds = np.asarray([int(row["fold"]) for row in fold_rows])
    nominal = np.asarray([float(row["nominal_deviance"]) for row in fold_rows])
    template = np.asarray([float(row["template_deviance"]) for row in fold_rows])
    nominal_tail = np.asarray(
        [float(row["nominal_tail_statistic"]) for row in fold_rows]
    )
    template_tail = np.asarray(
        [float(row["template_tail_statistic"]) for row in fold_rows]
    )

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.2))
    width = 0.36
    axes[0].bar(folds - width / 2, nominal, width, color="#D1495B", label="Frozen nominal")
    axes[0].bar(folds + width / 2, template, width, color="#4C78A8", label="Adaptive template")
    axes[0].set_xlabel("Held-out fold")
    axes[0].set_ylabel("Bohm-Zech deviance")
    axes[0].set_xticks(folds)
    axes[0].legend(frameon=False, fontsize=11)

    axes[1].plot(folds, nominal_tail, "o-", color="#D1495B", label="Frozen nominal")
    axes[1].plot(folds, template_tail, "s--", color="#4C78A8", label="Adaptive template")
    axes[1].set_xlabel("Held-out fold")
    axes[1].set_ylabel("High-side cumulative residual")
    axes[1].set_xticks(folds)
    axes[1].legend(frameon=False, fontsize=11)
    fig.suptitle(f"Signal-template cross-validation: {label}, m(l*) = {mass} GeV", fontsize=16)
    fig.tight_layout()
    fig.savefig(output_prefix.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output_prefix.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.folds < 3:
        parser.error("--folds must be at least 3")

    ROOT.gROOT.SetBatch(True)
    gof = load_gof_tools()
    if args.label not in gof.CHANNELS:
        parser.error(f"unsupported label: {args.label}")
    fit_result = TOOLS_DIR / "sigfit" / "AN_260710_sigfit_final" / "fit_results" / (
        f"AN_260710rangefix_finalmllg{args.label}fitResult.txt"
    )
    row = gof.read_fit_row(fit_result, args.mass)
    values, weights, _, _, tree_path = gof.load_inputs(
        args.label, args.mass, row["fit_min"], row["fit_max"]
    )
    frozen = np.asarray([row[name] for name in gof.PARAMETER_NAMES], dtype=float)
    total_neff = float(weights.sum() ** 2 / np.sum(weights**2))
    bins = min(30, max(12, int(total_neff // 150.0)))

    rng = np.random.default_rng(args.seed)
    assignment = np.empty(len(values), dtype=int)
    assignment[rng.permutation(len(values))] = np.arange(len(values)) % args.folds
    signal_tools = gof.load_signal_tools()
    grid = np.linspace(0.0, 13000.0, 6501)

    fold_rows = []
    for fold in range(args.folds):
        validation = assignment == fold
        training = ~validation
        edges = weighted_quantile_edges(
            values[training],
            weights[training],
            row["fit_min"],
            row["fit_max"],
            bins,
        )
        train_sumw, train_sumw2 = gof.weighted_histogram(
            values[training], weights[training], edges
        )
        validation_sumw, validation_sumw2 = gof.weighted_histogram(
            values[validation], weights[validation], edges
        )
        if np.any(validation_sumw <= 0.0) or np.any(validation_sumw2 <= 0.0):
            raise RuntimeError(f"fold {fold}: empty validation template bin")

        template_probabilities = train_sumw / train_sumw.sum()
        nominal_probabilities = gof.bin_probabilities(
            signal_tools, grid, edges, frozen
        )
        validation_total = validation_sumw.sum()
        template_expected = validation_total * template_probabilities
        nominal_expected = validation_total * nominal_probabilities
        template_deviance, validation_neff = gof.bohm_zech_deviance(
            validation_sumw, validation_sumw2, template_expected
        )
        nominal_deviance, _ = gof.bohm_zech_deviance(
            validation_sumw, validation_sumw2, nominal_expected
        )
        template_tail = gof.tail_statistic(
            validation_sumw, validation_sumw2, template_expected
        )
        nominal_tail = gof.tail_statistic(
            validation_sumw, validation_sumw2, nominal_expected
        )
        template_pulls = pull_metrics(
            validation_sumw, validation_sumw2, template_expected
        )
        nominal_pulls = pull_metrics(
            validation_sumw, validation_sumw2, nominal_expected
        )
        fold_rows.append(
            {
                "year_channel": args.label,
                "mass_GeV": args.mass,
                "fold": fold + 1,
                "template_bins": bins,
                "train_events": int(np.count_nonzero(training)),
                "validation_events": int(np.count_nonzero(validation)),
                "minimum_train_bin_effective_events": float(
                    np.min(effective_counts(train_sumw, train_sumw2))
                ),
                "minimum_validation_bin_effective_events": float(
                    np.min(validation_neff)
                ),
                "nominal_deviance": nominal_deviance,
                "template_deviance": template_deviance,
                "template_over_nominal_deviance": template_deviance
                / nominal_deviance,
                "nominal_tail_statistic": nominal_tail,
                "template_tail_statistic": template_tail,
                "nominal_pull_rms": nominal_pulls["pull_rms"],
                "template_pull_rms": template_pulls["pull_rms"],
                "nominal_max_abs_pull": nominal_pulls["max_abs_pull"],
                "template_max_abs_pull": template_pulls["max_abs_pull"],
                "nominal_count_abs_pull_above3": nominal_pulls[
                    "count_abs_pull_above3"
                ],
                "template_count_abs_pull_above3": template_pulls[
                    "count_abs_pull_above3"
                ],
            }
        )

    nominal_deviance = float(sum(float(row["nominal_deviance"]) for row in fold_rows))
    template_deviance = float(sum(float(row["template_deviance"]) for row in fold_rows))
    nominal_tail = float(max(float(row["nominal_tail_statistic"]) for row in fold_rows))
    template_tail = float(max(float(row["template_tail_statistic"]) for row in fold_rows))
    summary = {
        "year_channel": args.label,
        "mass_GeV": args.mass,
        "fit_range_min_GeV": row["fit_min"],
        "fit_range_max_GeV": row["fit_max"],
        "folds": args.folds,
        "template_bins": bins,
        "num_events": int(len(values)),
        "total_effective_events": total_neff,
        "split_seed": args.seed,
        "nominal_cv_deviance": nominal_deviance,
        "template_cv_deviance": template_deviance,
        "template_over_nominal_cv_deviance": template_deviance
        / nominal_deviance,
        "nominal_max_fold_tail_statistic": nominal_tail,
        "template_max_fold_tail_statistic": template_tail,
        "template_over_nominal_tail_statistic": template_tail / nominal_tail,
        "minimum_train_bin_effective_events": min(
            float(row["minimum_train_bin_effective_events"]) for row in fold_rows
        ),
        "minimum_validation_bin_effective_events": min(
            float(row["minimum_validation_bin_effective_events"]) for row in fold_rows
        ),
        "fit_result": str(fit_result.resolve()),
        "signal_tree": str(tree_path.resolve()),
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.output_dir / f"template_cv_{args.label}_m{args.mass}"
    write_tsv(prefix.with_name(prefix.name + "_folds.tsv"), fold_rows)
    write_tsv(prefix.with_name(prefix.name + "_summary.tsv"), [summary])
    with prefix.with_name(prefix.name + "_summary.json").open("w") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
        handle.write("\n")
    plot_folds(prefix, args.label, args.mass, fold_rows)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
