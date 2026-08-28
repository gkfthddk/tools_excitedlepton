#!/usr/bin/env python3
"""Build a positive vertical morph from nominal and EGM-shifted KDEs."""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as hep
import numpy as np
import ROOT


TOOLS_DIR = Path(__file__).resolve().parents[2]
COMMON_SCRIPT = (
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


def make_kde(name, observable, values, weights, rho: float):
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
        f"signal_{name}",
        f"weighted mirrored {name} signal KDE",
        observable,
        data,
        ROOT.RooKeysPdf.MirrorBoth,
        rho,
    )
    return pdf, data, weight_var


def evaluate(pdf, observable, grid: np.ndarray) -> np.ndarray:
    obs_set = ROOT.RooArgSet(observable)
    values = np.empty_like(grid)
    for index, mass in enumerate(grid):
        observable.setVal(float(mass))
        values[index] = pdf.getVal(obs_set)
    integral = float(np.trapz(values, grid))
    if not np.isfinite(integral) or integral <= 0.0:
        raise RuntimeError(f"invalid numerical integral for {pdf.GetName()}")
    return values / integral


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-workspace", type=Path, required=True)
    parser.add_argument("--source-card", type=Path, required=True)
    parser.add_argument("--signal-tree", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--label", default="18Estar")
    parser.add_argument("--mass", type=int, default=250)
    parser.add_argument("--nuisance", default="egm_scale_2018")
    parser.add_argument("--rho", type=float, default=1.0)
    parser.add_argument("--grid-points", type=int, default=501)
    args = parser.parse_args()
    if args.rho <= 0.0 or args.grid_points < 101:
        parser.error("rho must be positive and grid-points must be at least 101")

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    common = load_module("workspace_tools", COMMON_SCRIPT)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    stem = f"{args.label}_m{args.mass}"
    output_workspace = args.output_dir / f"workspace_{stem}_kdemorph.root"
    output_card = args.output_dir / f"card_{stem}_kdemorph.txt"
    control_card = args.output_dir / f"card_{stem}_analytic_control.txt"
    output_report = args.output_dir / "kdemorph_compatibility.json"
    output_plot = args.output_dir / "kdemorph_response"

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
        raise RuntimeError("source workspace is missing required objects")
    pdf_index_name = category.GetName()
    minimum = float(source_obs.getMin())
    maximum = float(source_obs.getMax())
    background_parameters = sorted(
        item.GetName()
        for item in background.getVariables()
        if item.InheritsFrom("RooRealVar")
        and item.GetName() != source_obs.GetName()
        and not item.isConstant()
    )

    tree_file = ROOT.TFile.Open(str(args.signal_tree), "READ")
    if not tree_file or tree_file.IsZombie():
        raise RuntimeError(f"cannot open {args.signal_tree}")
    tree = tree_file.Get("SSBMiniTree")
    branches = {
        "down": "mllgEGMsd",
        "nominal": "mllg",
        "up": "mllgEGMsu",
    }
    required = [*branches.values(), "Wpu"]
    if not tree or any(not tree.GetBranch(branch) for branch in required):
        raise RuntimeError("signal tree is missing an EGM scale branch or Wpu")
    arrays = ROOT.RDataFrame(tree).AsNumpy(required)
    all_weights = np.asarray(arrays["Wpu"], dtype=float)

    output = ROOT.RooWorkspace("workspace", "workspace")
    common.workspace_import(output, data)
    common.workspace_import(output, category)
    common.workspace_import(output, norm)
    common.workspace_import(output, background, ROOT.RooFit.RecycleConflictNodes())
    observable = output.var(source_obs.GetName())
    if not observable:
        raise RuntimeError("observable was not imported into output workspace")

    components = {}
    retained = []
    sample_summary = {}
    for name, branch in branches.items():
        values = np.asarray(arrays[branch], dtype=float)
        selected = (
            np.isfinite(values)
            & np.isfinite(all_weights)
            & (all_weights > 0.0)
            & (values >= minimum)
            & (values <= maximum)
        )
        values = values[selected]
        weights = all_weights[selected]
        if values.size == 0:
            raise RuntimeError(f"empty {name} signal sample")
        pdf, dataset, weight_var = make_kde(name, observable, values, weights, args.rho)
        components[name] = pdf
        retained.extend((pdf, dataset, weight_var))
        sample_summary[name] = {
            "branch": branch,
            "events": int(values.size),
            "sum_weights": float(weights.sum()),
            "effective_events": float(weights.sum() ** 2 / np.sum(weights**2)),
        }

    theta = ROOT.RooRealVar(args.nuisance, args.nuisance, 0.0, -5.0, 5.0)
    down_fraction = ROOT.RooFormulaVar(
        "egm_scale_down_fraction",
        "capped down-template fraction",
        "TMath::Min(1.,TMath::Max(0.,-@0))",
        ROOT.RooArgList(theta),
    )
    nominal_fraction = ROOT.RooFormulaVar(
        "egm_scale_nominal_fraction",
        "capped nominal-template fraction",
        "1.-TMath::Min(1.,TMath::Abs(@0))",
        ROOT.RooArgList(theta),
    )
    signal = ROOT.RooAddPdf(
        "signal",
        "positive piecewise EGM-shifted KDE morph",
        ROOT.RooArgList(
            components["down"], components["nominal"], components["up"]
        ),
        ROOT.RooArgList(down_fraction, nominal_fraction),
    )
    retained.extend((theta, down_fraction, nominal_fraction, signal))
    common.workspace_import(output, signal, ROOT.RooFit.RecycleConflictNodes())

    output_file = ROOT.TFile.Open(str(output_workspace), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"cannot create {output_workspace}")
    output.Write()
    output_file.Close()
    tree_file.Close()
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
    if not check_file or check_file.IsZombie():
        raise RuntimeError("failed to reload output workspace")
    check = common.get_workspace(check_file)
    check_obs = check.var(source_obs.GetName())
    check_theta = check.var(args.nuisance)
    check_signal = check.pdf("signal")
    check_components = {name: check.pdf(f"signal_{name}") for name in branches}
    if (
        not check_obs
        or not check_theta
        or not check_signal
        or any(not pdf for pdf in check_components.values())
    ):
        raise RuntimeError("reloaded workspace is missing morph objects")

    grid = np.linspace(minimum, maximum, args.grid_points)
    component_curves = {
        name: evaluate(pdf, check_obs, grid) for name, pdf in check_components.items()
    }
    theta_values = (-5.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0, 5.0)
    curves = {}
    roo_integrals = {}
    minima = {}
    obs_set = ROOT.RooArgSet(check_obs)
    for value in theta_values:
        check_theta.setVal(value)
        curves[value] = evaluate(check_signal, check_obs, grid)
        roo_integrals[value] = float(
            check_signal.createIntegral(obs_set, ROOT.RooFit.NormSet(obs_set)).getVal()
        )
        minima[value] = float(np.min(curves[value]))

    endpoint_map = {-1.0: "down", 0.0: "nominal", 1.0: "up"}
    endpoint_tv = {
        value: 0.5
        * float(np.trapz(np.abs(curves[value] - component_curves[name]), grid))
        for value, name in endpoint_map.items()
    }
    check_theta.setVal(0.0)
    generated = check_signal.generate(obs_set, ROOT.RooFit.NumEvents(500))
    generated_values = [
        float(generated.get(index).getRealValue(check_obs.GetName()))
        for index in range(generated.numEntries())
    ]
    dependencies = sorted(
        item.GetName()
        for item in check_signal.getVariables()
        if item.GetName() != check_obs.GetName()
    )
    technical_pass = bool(
        check_signal.ClassName() == "RooAddPdf"
        and args.nuisance in dependencies
        and all(
            math.isfinite(value) and abs(value - 1.0) < 1.0e-6
            for value in roo_integrals.values()
        )
        and all(math.isfinite(value) and value >= 0.0 for value in minima.values())
        and all(value <= 1.0e-4 for value in endpoint_tv.values())
        and generated.numEntries() == 500
        and min(generated_values) >= minimum
        and max(generated_values) <= maximum
    )

    plt.style.use(hep.style.CMS)
    fig, (axis, ratio_axis) = plt.subplots(
        2,
        1,
        figsize=(9.0, 7.5),
        sharex=True,
        constrained_layout=True,
        gridspec_kw={"height_ratios": [3.2, 1.0]},
    )
    styles = {
        -1.0: ("#4C78A8", r"$\theta=-1$ (actual down KDE)"),
        0.0: ("#222222", r"$\theta=0$ (nominal KDE)"),
        1.0: ("#D1495B", r"$\theta=+1$ (actual up KDE)"),
    }
    nominal = curves[0.0]
    cdf = np.concatenate(
        ([0.0], np.cumsum(0.5 * (nominal[:-1] + nominal[1:]) * np.diff(grid)))
    )
    visible = (grid >= np.interp(0.001, cdf, grid)) & (
        grid <= np.interp(0.999, cdf, grid)
    )
    ratio_valid = visible & (nominal > 1.0e-4 * np.max(nominal))
    for value in (-1.0, 0.0, 1.0):
        color, label = styles[value]
        axis.plot(grid[visible], curves[value][visible], color=color, label=label)
        ratio_axis.plot(
            grid[ratio_valid], curves[value][ratio_valid] / nominal[ratio_valid],
            color=color,
        )
    axis.set_ylabel("Unit-normalized density")
    axis.set_title(f"{args.label} M{args.mass} actual shifted-KDE morph")
    axis.legend(frameon=False, fontsize=10)
    ratio_axis.axhline(1.0, color="#777777", linewidth=1.0)
    ratio_axis.set_ylabel("Var./nom.")
    ratio_axis.set_xlabel(r"$M_{\ell\ell\gamma}$ [GeV]")
    fig.savefig(output_plot.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output_plot.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    report = {
        "source_workspace": str(args.source_workspace.resolve()),
        "output_workspace": str(output_workspace.resolve()),
        "output_card": str(output_card.resolve()),
        "signal_tree": str(args.signal_tree.resolve()),
        "label": args.label,
        "mass_GeV": args.mass,
        "rho": args.rho,
        "workspace_range_GeV": [minimum, maximum],
        "samples": sample_summary,
        "morph_class": check_signal.ClassName(),
        "morph_setting": "positive_piecewise_vertical",
        "horizontal_morphing": False,
        "extrapolation_policy": "cap_at_plus_or_minus_one",
        "nuisance": args.nuisance,
        "nuisance_range": [float(check_theta.getMin()), float(check_theta.getMax())],
        "dependencies": dependencies,
        "theta_scan": list(theta_values),
        "roo_integrals": {str(key): value for key, value in roo_integrals.items()},
        "minimum_normalized_grid_values": {
            str(key): value for key, value in minima.items()
        },
        "endpoint_total_variation": {
            str(key): value for key, value in endpoint_tv.items()
        },
        "generated_entries": int(generated.numEntries()),
        "generated_range_GeV": [min(generated_values), max(generated_values)],
        "workspace_reload_ok": True,
        "technical_compatibility_pass": technical_pass,
    }
    output_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    check_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if technical_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
