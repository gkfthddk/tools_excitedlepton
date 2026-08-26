#!/usr/bin/env python3
"""Summarize the Asimov MultiDimFit result for one numerical-convolution test."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import ROOT


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root_file", type=Path)
    parser.add_argument("--mass", type=int, required=True)
    parser.add_argument("--elapsed-seconds", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    root_file = ROOT.TFile.Open(str(args.root_file), "READ")
    tree = root_file.Get("limit") if root_file else None
    if not tree or tree.GetEntries() == 0:
        raise RuntimeError(f"missing limit tree in {args.root_file}")
    rows = []
    for entry in tree:
        rows.append(
            {
                "r": float(entry.r),
                "deltaNLL": float(entry.deltaNLL),
                "quantileExpected": float(entry.quantileExpected),
            }
        )
    finite = all(
        math.isfinite(row["r"]) and math.isfinite(row["deltaNLL"]) for row in rows
    )
    best_rows = [row for row in rows if row["quantileExpected"] < -0.5]
    if len(best_rows) != 1:
        raise RuntimeError("expected exactly one best-fit row")
    best = best_rows[0]
    lower_rows = [
        row for row in rows if -0.5 < row["quantileExpected"] < 0.0
    ]
    upper_rows = [row for row in rows if row["quantileExpected"] > 0.0]
    report = {
        "mass_GeV": args.mass,
        "root_file": str(args.root_file.resolve()),
        "elapsed_seconds": args.elapsed_seconds,
        "entries": rows,
        "best_fit_r": best["r"],
        "lower_68_r": lower_rows[0]["r"] if len(lower_rows) == 1 else None,
        "upper_68_r": upper_rows[0]["r"] if len(upper_rows) == 1 else None,
        "finite": finite,
        "recovery_pass": bool(finite and abs(best["r"] - 1.0) < 0.05),
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    root_file.Close()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["recovery_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
