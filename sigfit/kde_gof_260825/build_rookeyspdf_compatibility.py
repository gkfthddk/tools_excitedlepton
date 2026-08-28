#!/usr/bin/env python3
"""Build and validate a weighted RooKeysPdf inside a copied v5 workspace."""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import ROOT


TOOLS_DIR = Path(__file__).resolve().parents[2]
GOF_SCRIPT = TOOLS_DIR / "sigfit" / "nominal_gof_260825" / "run_nominal_signal_gof.py"
HIST_COMPAT_SCRIPT = (
    TOOLS_DIR
    / "sigfit"
    / "template_gof_260825"
    / "build_roohistpdf_compatibility.py"
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--source-workspace", type=Path, required=True)
    parser.add_argument("--source-card", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--rho", type=float, default=1.0)
    parser.add_argument(
        "--scale-aware",
        action="store_true",
        help="make the electron KDE depend on the existing EGM scale nuisance",
    )
    args = parser.parse_args()
    if args.rho <= 0.0:
        parser.error("--rho must be positive")

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    gof = load_module("nominal_gof_tools", GOF_SCRIPT)
    common = load_module("hist_compat_tools", HIST_COMPAT_SCRIPT)
    if args.label not in gof.CHANNELS:
        parser.error(f"unsupported label: {args.label}")

    fit_result = TOOLS_DIR / "sigfit" / "AN_260710_sigfit_final" / "fit_results" / (
        f"AN_260710rangefix_finalmllg{args.label}fitResult.txt"
    )
    fit_row = gof.read_fit_row(fit_result, args.mass)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_scaleaware" if args.scale_aware else ""
    output_workspace = args.output_dir / (
        f"workspace_{args.label}_m{args.mass}_rookeyspdf{suffix}.root"
    )
    output_card = args.output_dir / (
        f"card_{args.label}_m{args.mass}_rookeyspdf{suffix}.txt"
    )
    control_card = args.output_dir / (
        f"card_{args.label}_m{args.mass}_analytic_control.txt"
    )
    output_report = args.output_dir / (
        f"compatibility_{args.label}_m{args.mass}{suffix}.json"
    )

    source_file = ROOT.TFile.Open(str(args.source_workspace), "READ")
    if not source_file or source_file.IsZombie():
        raise RuntimeError(f"cannot open {args.source_workspace}")
    source = common.get_workspace(source_file)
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

    output = ROOT.RooWorkspace("workspace", "workspace")
    common.workspace_import(output, data)
    common.workspace_import(output, category)
    common.workspace_import(output, norm)
    common.workspace_import(output, background, ROOT.RooFit.RecycleConflictNodes())
    obs = output.var(source_obs.GetName())
    if not obs:
        raise RuntimeError("observable was not imported with source data/background")
    if obs.getMin() != workspace_min or obs.getMax() != workspace_max:
        raise RuntimeError("output observable range differs from source workspace")

    if args.scale_aware and not args.label.endswith("Estar"):
        raise RuntimeError("the first scale-aware implementation supports Estar only")
    training_obs = (
        ROOT.RooRealVar(
            "kde_training_mllg",
            "nominal signal MC mass",
            workspace_min,
            workspace_max,
        )
        if args.scale_aware
        else obs
    )
    weight_var = ROOT.RooRealVar("kde_weight", "signal MC weight", 1.0, 0.0, 1.0e6)
    training_vars = ROOT.RooArgSet(training_obs, weight_var)
    training = ROOT.RooDataSet(
        "kde_training_data",
        "weighted signal MC for KDE",
        training_vars,
        ROOT.RooFit.WeightVar(weight_var),
    )
    for value, weight in zip(values, weights):
        training_obs.setVal(float(value))
        weight_var.setVal(float(weight))
        training.add(training_vars, float(weight))
    scale_nuisance_name = None
    scale_up = None
    scale_down = None
    if args.scale_aware:
        year = f"20{args.label[:2]}"
        scale_nuisance_name = f"egm_scale_{year}"
        source_theta = source.var(scale_nuisance_name)
        source_up = source.var("egm_scale_up_rel")
        source_down = source.var("egm_scale_down_rel")
        if not source_theta or not source_up or not source_down:
            raise RuntimeError("source workspace is missing EGM scale inputs")
        scale_up = float(source_up.getVal())
        scale_down = float(source_down.getVal())
        theta = ROOT.RooRealVar(
            scale_nuisance_name, scale_nuisance_name, 0.0, -5.0, 5.0
        )
        up_rel = ROOT.RooRealVar(
            "egm_scale_up_rel", "EGM up relative shift", scale_up
        )
        down_rel = ROOT.RooRealVar(
            "egm_scale_down_rel", "EGM down relative shift", scale_down
        )
        up_rel.setConstant(True)
        down_rel.setConstant(True)
        scaled_coordinate = ROOT.RooFormulaVar(
            "kde_scaled_coordinate",
            "nominal coordinate for a shifted KDE",
            "@0/(1 + (@3>=0)*@1*@3 + (@3<0)*@2*(-@3))",
            ROOT.RooArgList(obs, up_rel, down_rel, theta),
        )
        signal = ROOT.RooKeysPdf(
            "signal",
            "weighted mirrored scale-aware signal KDE",
            scaled_coordinate,
            training_obs,
            training,
            ROOT.RooKeysPdf.MirrorBoth,
            args.rho,
        )
    else:
        signal = ROOT.RooKeysPdf(
            "signal",
            "weighted mirrored signal KDE",
            obs,
            training,
            ROOT.RooKeysPdf.MirrorBoth,
            args.rho,
        )
    common.workspace_import(output, signal)

    output_file = ROOT.TFile.Open(str(output_workspace), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"cannot create {output_workspace}")
    output.Write()
    output_file.Close()
    source_file.Close()
    common.copy_card(
        args.source_card,
        output_card,
        args.source_workspace,
        output_workspace,
        background_parameters,
        pdf_index_name,
    )
    common.copy_card(
        args.source_card,
        control_card,
        args.source_workspace,
        args.source_workspace,
        background_parameters,
        pdf_index_name,
    )

    check_file = ROOT.TFile.Open(str(output_workspace), "READ")
    check = common.get_workspace(check_file)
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
    grid = np.linspace(workspace_min, workspace_max, 1001)
    grid_values = []
    for value in grid:
        check_obs.setVal(float(value))
        grid_values.append(float(check_signal.getVal(obs_set)))
    finite_nonnegative = all(
        math.isfinite(value) and value >= 0.0 for value in grid_values
    )
    generated = check_signal.generate(obs_set, ROOT.RooFit.NumEvents(2000))
    generated_values = [
        float(generated.get(index).getRealValue(check_obs.GetName()))
        for index in range(generated.numEntries())
    ]
    generated_inside = bool(
        min(generated_values) >= workspace_min
        and max(generated_values) <= workspace_max
    )
    dependencies = sorted(
        item.GetName()
        for item in check_signal.getVariables()
        if item.GetName() != check_obs.GetName()
    )
    report = {
        "label": args.label,
        "mass_GeV": args.mass,
        "mirror": "MirrorBoth",
        "rho": args.rho,
        "scale_aware": args.scale_aware,
        "scale_nuisance": scale_nuisance_name,
        "scale_up_relative": scale_up,
        "scale_down_relative": scale_down,
        "source_workspace": str(args.source_workspace.resolve()),
        "output_workspace": str(output_workspace.resolve()),
        "output_card": str(output_card.resolve()),
        "analytic_control_card": str(control_card.resolve()),
        "signal_tree": str(tree_path.resolve()),
        "signal_fit_range": [float(fit_row["fit_min"]), float(fit_row["fit_max"])],
        "workspace_range": [workspace_min, workspace_max],
        "training_events": int(len(values)),
        "training_sum_weights": float(weights.sum()),
        "training_effective_events": total_neff,
        "workspace_reload_ok": True,
        "integral": float(integral),
        "grid_values_finite_nonnegative": finite_nonnegative,
        "minimum_grid_value": float(min(grid_values)),
        "maximum_grid_value": float(max(grid_values)),
        "generated_class": generated.ClassName(),
        "generated_entries": int(generated.numEntries()),
        "generated_sum_entries": float(generated.sumEntries()),
        "generated_inside_workspace_range": generated_inside,
        "signal_non_observable_dependencies": dependencies,
        "scale_nuisance_dependency_present": any(
            "scale_" in name for name in dependencies
        ),
        "technical_roofit_compatibility_pass": bool(
            abs(integral - 1.0) < 1.0e-9
            and finite_nonnegative
            and generated.numEntries() == 2000
            and abs(generated.sumEntries() - 2000.0) < 1.0e-9
            and generated_inside
            and (
                not args.scale_aware
                or scale_nuisance_name in dependencies
            )
        ),
    }
    output_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    check_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
