#!/usr/bin/env python3
"""Audit a serialized Combine workspace containing the log-CB FFT signal."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--grid-points", type=int, default=501)
    args = parser.parse_args()

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    root_file = ROOT.TFile.Open(str(args.workspace), "READ")
    workspace = root_file.Get("w") if root_file else None
    if not workspace:
        raise RuntimeError(f"missing Combine workspace in {args.workspace}")
    observable = workspace.var("mllg") or workspace.var("Mllg")
    signal = workspace.pdf("shapeSig_signal_eeg")
    theta = workspace.var("egm_scale_2018")
    if not observable or not signal or not theta:
        raise RuntimeError("Combine workspace is missing signal objects")
    obs_set = ROOT.RooArgSet(observable)
    grid = np.linspace(observable.getMin(), observable.getMax(), args.grid_points)
    scans = {}
    passed = signal.ClassName() == "RooFFTConvPdf"
    for theta_value in (-1.0, 0.0, 1.0):
        theta.setVal(theta_value)
        values = []
        for point in grid:
            observable.setVal(float(point))
            values.append(float(signal.getVal(obs_set)))
        values = np.asarray(values)
        area = float(np.trapz(values, grid))
        scans[str(theta_value)] = {
            "area": area,
            "finite": bool(np.all(np.isfinite(values))),
            "nonzero_points": int(np.count_nonzero(values)),
            "maximum": float(np.max(values)),
        }
        passed &= bool(
            np.all(np.isfinite(values))
            and abs(area - 1.0) < 0.03
            and np.max(values) > 0
        )
    dependencies = sorted(
        item.GetName()
        for item in signal.getVariables()
        if item.GetName() != observable.GetName()
    )
    passed &= "egm_scale_2018" in dependencies
    report = {
        "workspace": str(args.workspace.resolve()),
        "signal_class": signal.ClassName(),
        "dependencies": dependencies,
        "theta_scan": scans,
        "technical_pass": bool(passed),
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    root_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
