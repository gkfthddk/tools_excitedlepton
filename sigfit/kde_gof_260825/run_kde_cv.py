#!/usr/bin/env python3
"""Cross-validate a weighted RooKeysPdf against the frozen nominal PDF."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
from pathlib import Path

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


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def kde_probabilities(
    observable: ROOT.RooRealVar,
    pdf: ROOT.RooKeysPdf,
    edges: np.ndarray,
    fold: int,
) -> np.ndarray:
    obs_set = ROOT.RooArgSet(observable)
    probabilities = []
    for index, (low, high) in enumerate(zip(edges[:-1], edges[1:])):
        range_name = f"fold{fold}_bin{index}"
        observable.setRange(range_name, float(low), float(high))
        probabilities.append(
            float(
                pdf.createIntegral(
                    obs_set,
                    ROOT.RooFit.NormSet(obs_set),
                    ROOT.RooFit.Range(range_name),
                ).getVal()
            )
        )
    result = np.asarray(probabilities)
    if np.any(~np.isfinite(result)) or np.any(result <= 0.0):
        raise FloatingPointError("invalid KDE bin probability")
    return result / result.sum()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--rho", type=float, default=1.0)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.folds < 3:
        parser.error("--folds must be at least 3")
    if args.rho <= 0.0:
        parser.error("--rho must be positive")

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    gof = load_module("nominal_gof_tools", GOF_SCRIPT)
    template = load_module("template_cv_tools", TEMPLATE_CV_SCRIPT)
    fit_result = TOOLS_DIR / "sigfit" / "AN_260710_sigfit_final" / "fit_results" / (
        f"AN_260710rangefix_finalmllg{args.label}fitResult.txt"
    )
    row = gof.read_fit_row(fit_result, args.mass)
    values, weights, _, _, tree_path = gof.load_inputs(
        args.label, args.mass, row["fit_min"], row["fit_max"]
    )
    total_neff = float(weights.sum() ** 2 / np.sum(weights**2))
    bins = min(30, max(12, int(total_neff // 150.0)))
    frozen = np.asarray([row[name] for name in gof.PARAMETER_NAMES], dtype=float)
    signal_tools = gof.load_signal_tools()
    grid = np.linspace(0.0, 13000.0, 6501)

    rng = np.random.default_rng(args.seed)
    assignment = np.empty(len(values), dtype=int)
    assignment[rng.permutation(len(values))] = np.arange(len(values)) % args.folds
    fold_rows = []
    for fold in range(args.folds):
        validation = assignment == fold
        training_mask = ~validation
        edges = template.weighted_quantile_edges(
            values[training_mask],
            weights[training_mask],
            row["fit_min"],
            row["fit_max"],
            bins,
        )
        validation_sumw, validation_sumw2 = gof.weighted_histogram(
            values[validation], weights[validation], edges
        )
        if np.any(validation_sumw <= 0.0) or np.any(validation_sumw2 <= 0.0):
            raise RuntimeError(f"fold {fold + 1}: empty validation bin")

        observable = ROOT.RooRealVar(
            f"mllg_fold{fold}",
            "mllg",
            float(row["fit_min"]),
            float(row["fit_max"]),
        )
        weight_var = ROOT.RooRealVar(
            f"weight_fold{fold}", "weight", 1.0, 0.0, 1.0e6
        )
        training_vars = ROOT.RooArgSet(observable, weight_var)
        training = ROOT.RooDataSet(
            f"training_fold{fold}",
            "weighted KDE training fold",
            training_vars,
            ROOT.RooFit.WeightVar(weight_var),
        )
        for value, weight in zip(values[training_mask], weights[training_mask]):
            observable.setVal(float(value))
            weight_var.setVal(float(weight))
            training.add(training_vars, float(weight))
        kde = ROOT.RooKeysPdf(
            f"kde_fold{fold}",
            "weighted mirrored KDE",
            observable,
            training,
            ROOT.RooKeysPdf.MirrorBoth,
            args.rho,
        )
        kde_prob = kde_probabilities(observable, kde, edges, fold)
        nominal_prob = gof.bin_probabilities(signal_tools, grid, edges, frozen)
        validation_total = validation_sumw.sum()
        kde_expected = validation_total * kde_prob
        nominal_expected = validation_total * nominal_prob
        kde_deviance, validation_neff = gof.bohm_zech_deviance(
            validation_sumw, validation_sumw2, kde_expected
        )
        nominal_deviance, _ = gof.bohm_zech_deviance(
            validation_sumw, validation_sumw2, nominal_expected
        )
        kde_tail = gof.tail_statistic(
            validation_sumw, validation_sumw2, kde_expected
        )
        nominal_tail = gof.tail_statistic(
            validation_sumw, validation_sumw2, nominal_expected
        )
        fold_rows.append(
            {
                "year_channel": args.label,
                "mass_GeV": args.mass,
                "fold": fold + 1,
                "rho": args.rho,
                "bins": bins,
                "training_events": int(np.count_nonzero(training_mask)),
                "validation_events": int(np.count_nonzero(validation)),
                "minimum_validation_bin_effective_events": float(
                    np.min(template.effective_counts(validation_sumw, validation_sumw2))
                ),
                "nominal_deviance": nominal_deviance,
                "kde_deviance": kde_deviance,
                "kde_over_nominal_deviance": kde_deviance / nominal_deviance,
                "nominal_tail_statistic": nominal_tail,
                "kde_tail_statistic": kde_tail,
                "kde_over_nominal_tail_statistic": kde_tail / nominal_tail,
            }
        )

    nominal_deviance = float(sum(row["nominal_deviance"] for row in fold_rows))
    kde_deviance = float(sum(row["kde_deviance"] for row in fold_rows))
    nominal_tail = float(max(row["nominal_tail_statistic"] for row in fold_rows))
    kde_tail = float(max(row["kde_tail_statistic"] for row in fold_rows))
    summary = {
        "year_channel": args.label,
        "mass_GeV": args.mass,
        "rho": args.rho,
        "mirror": "MirrorBoth",
        "folds": args.folds,
        "bins": bins,
        "events": int(len(values)),
        "effective_events": total_neff,
        "split_seed": args.seed,
        "nominal_cv_deviance": nominal_deviance,
        "kde_cv_deviance": kde_deviance,
        "kde_over_nominal_cv_deviance": kde_deviance / nominal_deviance,
        "nominal_max_fold_tail_statistic": nominal_tail,
        "kde_max_fold_tail_statistic": kde_tail,
        "kde_over_nominal_tail_statistic": kde_tail / nominal_tail,
        "minimum_validation_bin_effective_events": min(
            row["minimum_validation_bin_effective_events"] for row in fold_rows
        ),
        "fit_result": str(fit_result.resolve()),
        "signal_tree": str(tree_path.resolve()),
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.output_dir / f"kde_cv_{args.label}_m{args.mass}"
    write_tsv(prefix.with_name(prefix.name + "_folds.tsv"), fold_rows)
    write_tsv(prefix.with_name(prefix.name + "_summary.tsv"), [summary])
    prefix.with_name(prefix.name + "_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
