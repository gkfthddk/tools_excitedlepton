#!/usr/bin/env python3
"""Use a log-domain CB tail with the existing FFT convolution in a v5 workspace."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import ROOT


def get_workspace(root_file: ROOT.TFile) -> ROOT.RooWorkspace:
    workspace = root_file.Get("workspace")
    if not workspace or not workspace.InheritsFrom("RooWorkspace"):
        raise RuntimeError(f"missing workspace in {root_file.GetName()}")
    return workspace


def workspace_import(workspace: ROOT.RooWorkspace, obj, *options) -> None:
    if workspace.Import(obj, *options):
        raise RuntimeError(f"failed to import {obj.GetName()}")


def copy_card(
    source_card: Path,
    output_card: Path,
    source_workspace: Path,
    output_workspace: Path,
    background_parameters: list[str],
    pdf_index: str,
) -> None:
    text = source_card.read_text()
    replacements = (str(source_workspace.resolve()), str(source_workspace))
    for old in replacements:
        updated = text.replace(old, str(output_workspace.resolve()))
        if updated != text:
            break
    else:
        raise RuntimeError(f"workspace path not found in {source_card}")
    declarations = [f"{name} flatParam" for name in background_parameters]
    declarations.append(f"{pdf_index} discrete")
    output_card.write_text(updated.rstrip() + "\n" + "\n".join(declarations) + "\n")


def evaluate(pdf, observable, grid: np.ndarray) -> np.ndarray:
    obs_set = ROOT.RooArgSet(observable)
    values = np.empty_like(grid)
    for index, point in enumerate(grid):
        observable.setVal(float(point))
        values[index] = float(pdf.getVal(obs_set))
    return values


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--source-workspace", type=Path, required=True)
    parser.add_argument("--source-card", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--grid-points", type=int, default=1001)
    args = parser.parse_args()
    if args.grid_points < 101:
        parser.error("grid-points must be >= 101")

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_workspace = args.output_dir / f"workspace_18Estar_m{args.mass}_logcbfft.root"
    output_card = args.output_dir / f"card_18Estar_m{args.mass}_logcbfft.txt"
    output_report = args.output_dir / "build_audit.json"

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
    required = {
        name: source.arg(name)
        for name in (
            "mean_nom",
            "sigma",
            "alpha",
            "n",
            "Gauss-mean",
            "Gsigma",
            "egm_scale_up_rel",
            "egm_scale_down_rel",
            "egm_scale_2018",
        )
    }
    if (
        not source_obs
        or not data
        or not background
        or not norm
        or not category
        or any(not item for item in required.values())
    ):
        raise RuntimeError("source workspace is missing required objects")

    background_parameters = sorted(
        item.GetName()
        for item in background.getVariables()
        if item.InheritsFrom("RooRealVar")
        and item.GetName() != source_obs.GetName()
        and not item.isConstant()
    )
    output = ROOT.RooWorkspace("workspace", "workspace")
    workspace_import(output, data)
    workspace_import(output, category)
    workspace_import(output, norm)
    workspace_import(output, background, ROOT.RooFit.RecycleConflictNodes())
    observable = output.var(source_obs.GetName())
    if not observable:
        raise RuntimeError("observable was not imported with data/background")

    def constant(name: str) -> ROOT.RooRealVar:
        source_arg = required[name]
        result = ROOT.RooRealVar(name, source_arg.GetTitle(), source_arg.getVal())
        result.setConstant(True)
        return result

    mean_nom = constant("mean_nom")
    sigma = constant("sigma")
    alpha = constant("alpha")
    tail_n = constant("n")
    gauss_mean = constant("Gauss-mean")
    gauss_sigma = constant("Gsigma")
    egm_up = constant("egm_scale_up_rel")
    egm_down = constant("egm_scale_down_rel")
    source_theta = required["egm_scale_2018"]
    theta = ROOT.RooRealVar(
        "egm_scale_2018",
        source_theta.GetTitle(),
        0.0,
        source_theta.getMin(),
        source_theta.getMax(),
    )
    mean = ROOT.RooFormulaVar(
        "mean",
        "mcb",
        "@0*(1 + (@3>=0)*@1*@3 + (@3<0)*@2*(-@3))",
        ROOT.RooArgList(mean_nom, egm_up, egm_down, theta),
    )
    # This is algebraically the single-sided RooCBShape tail for alpha < 0,
    # evaluated in log space to avoid the overflowing A=(n/|alpha|)^n term.
    cb_expression = (
        "(((@0-@1)/@2)<=abs(@3))"
        "?exp(-0.5*pow(((@0-@1)/@2),2))"
        ":exp(-0.5*pow(@3,2)+@4*(log(@4/abs(@3))"
        "-log(@4/abs(@3)-abs(@3)+((@0-@1)/@2))))"
    )
    cb = ROOT.RooGenericPdf(
        "cb", "single-sided CB with log-domain tail", cb_expression,
        ROOT.RooArgList(observable, mean, sigma, alpha, tail_n),
    )
    gauss = ROOT.RooGaussian(
        "gauss", "gauss", observable, gauss_mean, gauss_sigma
    )
    signal = ROOT.RooFFTConvPdf(
        "signal", "CB (X) Gaussian FFT convolution", observable, cb, gauss
    )
    retained = (
        mean_nom,
        sigma,
        alpha,
        tail_n,
        gauss_mean,
        gauss_sigma,
        egm_up,
        egm_down,
        theta,
        mean,
        cb,
        gauss,
        signal,
    )
    workspace_import(output, signal, ROOT.RooFit.RecycleConflictNodes())

    output_file = ROOT.TFile.Open(str(output_workspace), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"cannot create {output_workspace}")
    output.Write()
    output_file.Close()
    copy_card(
        args.source_card,
        output_card,
        args.source_workspace,
        output_workspace,
        background_parameters,
        category.GetName(),
    )

    check_file = ROOT.TFile.Open(str(output_workspace), "READ")
    check = get_workspace(check_file)
    check_obs = check.var(source_obs.GetName())
    check_signal = check.pdf("signal")
    check_theta = check.var("egm_scale_2018")
    if not check_obs or not check_signal or not check_theta:
        raise RuntimeError("reloaded candidate is missing signal objects")
    grid = np.linspace(check_obs.getMin(), check_obs.getMax(), args.grid_points)
    theta_scan = {}
    technical_pass = check_signal.ClassName() == "RooFFTConvPdf"
    for value in (-1.0, 0.0, 1.0):
        check_theta.setVal(value)
        curve = evaluate(check_signal, check_obs, grid)
        area = float(np.trapz(curve, grid))
        theta_scan[str(value)] = {
            "numerical_area": area,
            "finite": bool(np.all(np.isfinite(curve))),
            "nonzero_points": int(np.count_nonzero(curve)),
            "maximum": float(np.max(curve)),
        }
        technical_pass &= bool(
            np.all(np.isfinite(curve))
            and abs(area - 1.0) < 0.02
            and np.max(curve) > 0.0
        )
    dependencies = sorted(
        item.GetName()
        for item in check_signal.getVariables()
        if item.GetName() != check_obs.GetName()
    )
    technical_pass &= "egm_scale_2018" in dependencies
    report = {
        "mass_GeV": args.mass,
        "source_workspace": str(args.source_workspace.resolve()),
        "output_workspace": str(output_workspace.resolve()),
        "output_card": str(output_card.resolve()),
        "signal_class": check_signal.ClassName(),
        "cb_implementation": "RooGenericPdf_log_domain_single_sided",
        "convolution_implementation": "RooFFTConvPdf",
        "parameters": {
            name: float(required[name].getVal())
            for name in required
            if name != "egm_scale_2018"
        },
        "dependencies": dependencies,
        "theta_scan": theta_scan,
        "workspace_reload_ok": True,
        "technical_pass": bool(technical_pass),
    }
    output_report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    check_file.Close()
    source_file.Close()
    del retained
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if technical_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
