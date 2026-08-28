#!/usr/bin/env python3
"""Build and validate a candidate RooHistPdf inside a copied v5 workspace."""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
from array import array
from pathlib import Path

import numpy as np
import ROOT


TOOLS_DIR = Path(__file__).resolve().parents[2]
CV_SCRIPT = Path(__file__).resolve().with_name("run_template_cv.py")


def load_cv_tools():
    spec = importlib.util.spec_from_file_location("template_cv_tools", CV_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {CV_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def get_workspace(root_file: ROOT.TFile) -> ROOT.RooWorkspace:
    workspace = root_file.Get("workspace")
    if not workspace or not workspace.InheritsFrom("RooWorkspace"):
        raise RuntimeError(f"missing RooWorkspace 'workspace' in {root_file.GetName()}")
    return workspace


def workspace_import(workspace: ROOT.RooWorkspace, obj, *options) -> None:
    if workspace.Import(obj, *options):
        raise RuntimeError(f"failed to import {obj.GetName()} into output workspace")


def copy_card(
    source: Path,
    output: Path,
    source_workspace: Path,
    output_workspace: Path,
    background_parameters: list[str],
    pdf_index: str,
) -> None:
    text = source.read_text()
    if source_workspace.resolve() == output_workspace.resolve():
        replaced = text
    else:
        replaced = text.replace(
            str(source_workspace.resolve()), str(output_workspace.resolve())
        )
        if replaced == text:
            replaced = text.replace(
                str(source_workspace), str(output_workspace.resolve())
            )
        if replaced == text:
            raise RuntimeError(f"workspace path {source_workspace} not found in {source}")
    declarations = [f"{name} flatParam" for name in background_parameters]
    declarations.append(f"{pdf_index} discrete")
    output.write_text(replaced.rstrip() + "\n" + "\n".join(declarations) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--source-workspace", type=Path, required=True)
    parser.add_argument("--source-card", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    cv = load_cv_tools()
    gof = cv.load_gof_tools()
    if args.label not in gof.CHANNELS:
        parser.error(f"unsupported label: {args.label}")

    fit_result = TOOLS_DIR / "sigfit" / "AN_260710_sigfit_final" / "fit_results" / (
        f"AN_260710rangefix_finalmllg{args.label}fitResult.txt"
    )
    row = gof.read_fit_row(fit_result, args.mass)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_workspace = args.output_dir / (
        f"workspace_{args.label}_m{args.mass}_roohistpdf.root"
    )
    output_card = args.output_dir / f"card_{args.label}_m{args.mass}_roohistpdf.txt"
    control_card = args.output_dir / f"card_{args.label}_m{args.mass}_analytic_control.txt"
    output_report = args.output_dir / f"compatibility_{args.label}_m{args.mass}.json"

    source_file = ROOT.TFile.Open(str(args.source_workspace), "READ")
    if not source_file or source_file.IsZombie():
        raise RuntimeError(f"cannot open {args.source_workspace}")
    source = get_workspace(source_file)
    source_obs = source.var("mllg") or source.var("Mllg")
    data = source.data("data")
    background = source.pdf("roomultipdf")
    norm = source.var("roomultipdf_norm")
    categories = [
        item for item in source.allCats() if item.GetName().startswith("pdf_index")
    ]
    category = categories[0] if len(categories) == 1 else None
    if not source_obs or not data or not background or not norm or not category:
        raise RuntimeError("source workspace is missing required data/background objects")
    workspace_min = float(source_obs.getMin())
    workspace_max = float(source_obs.getMax())
    values, weights, _, _, tree_path = gof.load_inputs(
        args.label, args.mass, workspace_min, workspace_max
    )
    total_neff = float(weights.sum() ** 2 / np.sum(weights**2))
    bins = min(30, max(12, int(total_neff // 150.0)))
    edges = cv.weighted_quantile_edges(
        values, weights, workspace_min, workspace_max, bins
    )
    background_parameters = sorted(
        item.GetName()
        for item in background.getVariables()
        if item.InheritsFrom("RooRealVar")
        and item.GetName() != source_obs.GetName()
        and not item.isConstant()
    )
    if not background_parameters:
        raise RuntimeError("source RooMultiPdf has no floating shape parameters")
    pdf_index_name = category.GetName()

    histogram = ROOT.TH1D(
        "signal_template_hist",
        "weighted signal template",
        bins,
        array("d", edges.tolist()),
    )
    histogram.Sumw2()
    for value, weight in zip(values, weights):
        histogram.Fill(float(value), float(weight))
    if any(
        histogram.GetBinContent(index) <= 0.0 for index in range(1, bins + 1)
    ):
        raise RuntimeError("RooHistPdf input contains an empty adaptive bin")

    output = ROOT.RooWorkspace("workspace", "workspace")
    workspace_import(output, data)
    workspace_import(output, category)
    workspace_import(output, norm)
    workspace_import(output, background, ROOT.RooFit.RecycleConflictNodes())
    obs = output.var(source_obs.GetName())
    if not obs:
        raise RuntimeError("observable was not imported with source data/background")
    if obs.getMin() != workspace_min or obs.getMax() != workspace_max:
        raise RuntimeError("output observable range differs from source workspace")

    data_hist = ROOT.RooDataHist(
        "signal_template_datahist",
        "weighted signal template",
        ROOT.RooArgList(obs),
        histogram,
    )
    signal = ROOT.RooHistPdf(
        "signal",
        "adaptive weighted signal template",
        ROOT.RooArgSet(obs),
        data_hist,
        0,
    )
    workspace_import(output, signal)

    output_file = ROOT.TFile.Open(str(output_workspace), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"cannot create {output_workspace}")
    output.Write()
    output_file.Close()
    source_file.Close()
    copy_card(
        args.source_card,
        output_card,
        args.source_workspace,
        output_workspace,
        background_parameters,
        pdf_index_name,
    )
    copy_card(
        args.source_card,
        control_card,
        args.source_workspace,
        args.source_workspace,
        background_parameters,
        pdf_index_name,
    )

    check_file = ROOT.TFile.Open(str(output_workspace), "READ")
    check = get_workspace(check_file)
    check_obs = check.var(source_obs.GetName())
    check_signal = check.pdf("signal")
    if (
        not check_obs
        or not check_signal
        or not check.pdf("roomultipdf")
        or not check.data("data")
    ):
        raise RuntimeError("reloaded workspace is missing required objects")
    obs_set = ROOT.RooArgSet(check_obs)
    integral = check_signal.createIntegral(
        obs_set, ROOT.RooFit.NormSet(obs_set)
    ).getVal()
    center_values = []
    for index in range(1, bins + 1):
        check_obs.setVal(0.5 * (edges[index - 1] + edges[index]))
        center_values.append(float(check_signal.getVal(ROOT.RooArgSet(check_obs))))
    generated = check_signal.generate(obs_set, ROOT.RooFit.NumEvents(2000))
    generated_values = [
        float(generated.get(index).getRealValue(check_obs.GetName()))
        for index in range(generated.numEntries())
    ]
    generated_min = min(generated_values)
    generated_max = max(generated_values)

    dependencies = sorted(
        item.GetName()
        for item in check_signal.getVariables()
        if item.GetName() != check_obs.GetName()
    )
    finite_positive = all(
        math.isfinite(value) and value > 0.0 for value in center_values
    )
    generated_inside = bool(
        generated_min >= workspace_min and generated_max <= workspace_max
    )
    report = {
        "label": args.label,
        "mass_GeV": args.mass,
        "source_workspace": str(args.source_workspace.resolve()),
        "output_workspace": str(output_workspace.resolve()),
        "output_card": str(output_card.resolve()),
        "analytic_control_card": str(control_card.resolve()),
        "signal_tree": str(tree_path.resolve()),
        "template_bins": bins,
        "effective_events": total_neff,
        "signal_fit_range": [float(row["fit_min"]), float(row["fit_max"])],
        "workspace_range": [workspace_min, workspace_max],
        "workspace_reload_ok": True,
        "integral": float(integral),
        "all_bin_center_values_finite_positive": finite_positive,
        "generated_class": generated.ClassName(),
        "generated_storage_entries": int(generated.numEntries()),
        "generated_total_events": float(generated.sumEntries()),
        "generated_range": [generated_min, generated_max],
        "generated_inside_workspace_range": generated_inside,
        "signal_non_observable_dependencies": dependencies,
        "scale_nuisance_dependency_present": any(
            "scale_" in name for name in dependencies
        ),
        "technical_roofit_compatibility_pass": bool(
            abs(integral - 1.0) < 1.0e-9
            and finite_positive
            and abs(generated.sumEntries() - 2000.0) < 1.0e-9
            and generated_inside
        ),
    }
    output_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    check_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
