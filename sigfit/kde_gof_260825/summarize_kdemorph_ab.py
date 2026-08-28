#!/usr/bin/env python3
"""Summarize the focused shifted-KDE morph Combine A/B check."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import ROOT


def read_fit(path: Path, nuisance_name: str) -> dict[str, object]:
    root_file = ROOT.TFile.Open(str(path), "READ")
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {path}")
    fit = root_file.Get("fit_s")
    tree = root_file.Get("tree_fit_sb")
    if not fit or not tree or tree.GetEntries() != 1:
        raise RuntimeError(f"missing single-entry fit_s result in {path}")
    tree.GetEntry(0)
    parameters = fit.floatParsFinal()
    nuisance = parameters.find(nuisance_name)
    result = {
        "r": float(tree.r),
        "r_error": float(tree.rErr),
        "encoded_fit_status": int(tree.fit_status),
        "encoded_central_status_pass": bool(
            tree.fit_status >= 0 and int(tree.fit_status) % 100 == 0
        ),
        "fit_result_status": int(fit.status()),
        "cov_qual": int(fit.covQual()),
        "edm": float(fit.edm()),
        "nuisance_value": float(nuisance.getVal()) if nuisance else None,
        "nuisance_error": float(nuisance.getError()) if nuisance else None,
        "uncertainty_quality_pass": bool(tree.rErr > 0.0 and fit.covQual() >= 2),
    }
    root_file.Close()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--label", default="18Estar")
    parser.add_argument("--mass", type=int, default=250)
    parser.add_argument("--nuisance", default="egm_scale_2018")
    parser.add_argument("--combine-bin", default="eeg")
    args = parser.parse_args()

    technical_path = args.run_dir / "kdemorph_compatibility.json"
    technical = json.loads(technical_path.read_text())
    stem = f"{args.label}_m{args.mass}"
    combined_path = args.run_dir / f"combined_{stem}_kdemorph.root"
    combined_file = ROOT.TFile.Open(str(combined_path), "READ")
    if not combined_file or combined_file.IsZombie():
        raise RuntimeError(f"cannot open {combined_path}")
    workspace = combined_file.Get("w")
    nuisance = workspace.var(args.nuisance) if workspace else None
    signal = (
        workspace.pdf(f"shapeSig_signal_{args.combine_bin}") if workspace else None
    )
    dependency_pass = bool(
        nuisance
        and signal
        and not nuisance.isConstant()
        and signal.dependsOn(nuisance)
    )
    combined_audit = {
        "workspace": str(combined_path.resolve()),
        "signal_pdf": signal.GetName() if signal else None,
        "signal_class": signal.ClassName() if signal else None,
        "nuisance_present": bool(nuisance),
        "nuisance_constant": nuisance.isConstant() if nuisance else None,
        "signal_depends_on_nuisance": bool(
            signal and nuisance and signal.dependsOn(nuisance)
        ),
        "dependency_pass": dependency_pass,
    }
    combined_file.Close()

    candidate = read_fit(
        args.run_dir / f"fitDiagnostics_kdemorph_m{args.mass}.root",
        args.nuisance,
    )
    control = read_fit(
        args.run_dir / f"fitDiagnostics_control_m{args.mass}.root",
        args.nuisance,
    )
    central_recovery_pass = bool(
        candidate["encoded_central_status_pass"]
        and control["encoded_central_status_pass"]
        and abs(candidate["r"] - 1.0) < 1.0e-3
        and abs(control["r"] - 1.0) < 1.0e-3
        and abs(candidate["r"] - control["r"]) < 1.0e-3
        and candidate["nuisance_value"] is not None
        and abs(candidate["nuisance_value"]) < 1.0e-3
    )
    report = {
        "technical_compatibility_pass": technical[
            "technical_compatibility_pass"
        ],
        "label": args.label,
        "mass_GeV": args.mass,
        "nuisance": args.nuisance,
        "combined_workspace_audit": combined_audit,
        "candidate": candidate,
        "analytic_control": control,
        "central_recovery_pass": central_recovery_pass,
        "uncertainty_quality_pass": bool(
            candidate["uncertainty_quality_pass"]
            and control["uncertainty_quality_pass"]
        ),
        "focused_feasibility_pass": bool(
            technical["technical_compatibility_pass"]
            and dependency_pass
            and central_recovery_pass
        ),
    }
    output = args.run_dir / "combine_ab_summary.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["focused_feasibility_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
