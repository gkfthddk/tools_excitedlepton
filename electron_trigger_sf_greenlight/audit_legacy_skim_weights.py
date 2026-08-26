#!/usr/bin/env python3
"""Audit the legacy electron-trigger SF on an existing SSBMiniTree file."""

import argparse
import json
import math
from pathlib import Path

import ROOT


REQUIRED_BRANCHES = (
    "Wevt",
    "Wsfl1",
    "Wsf",
    "Wpu",
    "prefiringweight",
    "lepton_corrected_pt",
    "lepton_eta",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Reconstruct etrig = SF_HLT2(e1)*SF_HLT2(e2) from the legacy "
            "passingHLT2 map and compare electron-trigger-SF-off/on weights."
        )
    )
    parser.add_argument("--year", choices=("2017", "2018"), required=True)
    parser.add_argument("--input", required=True, help="Legacy skim ROOT file")
    parser.add_argument("--sf-map", required=True, help="passingHLT2 ROOT map")
    parser.add_argument("--tree", default="SSBMiniTree")
    parser.add_argument("--hist", default="EGamma_SF2D")
    parser.add_argument(
        "--max-events",
        type=int,
        default=0,
        help="Maximum events to inspect; 0 means all events in the file",
    )
    parser.add_argument("--output", required=True, help="Output JSON summary")
    return parser.parse_args()


def finite(value: float) -> bool:
    return math.isfinite(float(value))


def main() -> int:
    args = parse_args()
    ROOT.gROOT.SetBatch(True)

    source = ROOT.TFile.Open(args.input, "READ")
    if not source or source.IsZombie():
        raise RuntimeError(f"Cannot open input ROOT file: {args.input}")
    tree = source.Get(args.tree)
    if not tree:
        raise RuntimeError(f"Tree {args.tree!r} is absent from {args.input}")

    branch_names = {branch.GetName() for branch in tree.GetListOfBranches()}
    missing = sorted(set(REQUIRED_BRANCHES) - branch_names)
    if missing:
        raise RuntimeError(f"Missing required branches: {', '.join(missing)}")

    sf_file = ROOT.TFile.Open(args.sf_map, "READ")
    if not sf_file or sf_file.IsZombie():
        raise RuntimeError(f"Cannot open SF ROOT file: {args.sf_map}")
    sf_hist = sf_file.Get(args.hist)
    if not sf_hist:
        raise RuntimeError(f"Histogram {args.hist!r} is absent from {args.sf_map}")

    total_entries = int(tree.GetEntries())
    entries_to_read = total_entries
    if args.max_events > 0:
        entries_to_read = min(entries_to_read, args.max_events)

    counts = {
        "read": 0,
        "valid": 0,
        "invalid_lepton_vectors": 0,
        "nonfinite_input": 0,
        "zero_or_nonfinite_map_sf": 0,
        "electron_pt_above_499": 0,
        "events_with_electron_pt_above_499": 0,
        "wsf_consistency_checked": 0,
        "wsf_consistency_failed": 0,
    }
    sum_weight_no_etrig = 0.0
    sum_weight_with_etrig = 0.0
    etrig_min = math.inf
    etrig_max = -math.inf
    max_relative_wsf_difference = 0.0

    xaxis = sf_hist.GetXaxis()
    yaxis = sf_hist.GetYaxis()

    for index in range(entries_to_read):
        tree.GetEntry(index)
        counts["read"] += 1

        pts = tree.lepton_corrected_pt
        etas = tree.lepton_eta
        if len(pts) < 2 or len(etas) < 2:
            counts["invalid_lepton_vectors"] += 1
            continue

        scalar_inputs = (
            tree.Wevt,
            tree.Wsfl1,
            tree.Wsf,
            tree.Wpu,
            tree.prefiringweight,
            pts[0],
            pts[1],
            etas[0],
            etas[1],
        )
        if not all(finite(value) for value in scalar_inputs):
            counts["nonfinite_input"] += 1
            continue

        overflows = int(pts[0] > 499.0) + int(pts[1] > 499.0)
        counts["electron_pt_above_499"] += overflows
        if overflows:
            counts["events_with_electron_pt_above_499"] += 1

        leg_sf = []
        for eta, pt in ((etas[0], pts[0]), (etas[1], pts[1])):
            xbin = xaxis.FindBin(float(eta))
            ybin = yaxis.FindBin(min(499.0, float(pt)))
            leg_sf.append(float(sf_hist.GetBinContent(xbin, ybin)))
        etrig = leg_sf[0] * leg_sf[1]
        if not finite(etrig) or etrig <= 0.0:
            counts["zero_or_nonfinite_map_sf"] += 1
            continue

        weight_no_etrig = float(tree.Wsfl1) * float(tree.Wpu)
        weight_with_etrig = weight_no_etrig * etrig
        if not finite(weight_no_etrig) or not finite(weight_with_etrig):
            counts["nonfinite_input"] += 1
            continue

        counts["valid"] += 1
        sum_weight_no_etrig += weight_no_etrig
        sum_weight_with_etrig += weight_with_etrig
        etrig_min = min(etrig_min, etrig)
        etrig_max = max(etrig_max, etrig)

        prefiring = float(tree.prefiringweight) if args.year == "2017" else 1.0
        denominator = float(tree.Wevt) * prefiring
        if denominator != 0.0 and float(tree.Wsfl1) != 0.0:
            nontrigger_sf = float(tree.Wsfl1) / denominator
            expected_wsf = nontrigger_sf * etrig
            counts["wsf_consistency_checked"] += 1
            scale = max(abs(expected_wsf), abs(float(tree.Wsf)), 1.0e-12)
            relative_difference = abs(float(tree.Wsf) - expected_wsf) / scale
            max_relative_wsf_difference = max(
                max_relative_wsf_difference, relative_difference
            )
            if relative_difference > 1.0e-9:
                counts["wsf_consistency_failed"] += 1

    relative_shift = None
    if sum_weight_no_etrig != 0.0:
        relative_shift = (
            sum_weight_with_etrig / sum_weight_no_etrig - 1.0
        )

    prefiring_term = " * prefiringweight" if args.year == "2017" else ""
    summary = {
        "year": args.year,
        "input": args.input,
        "tree": args.tree,
        "sf_map": args.sf_map,
        "histogram": args.hist,
        "total_entries_in_file": total_entries,
        "requested_max_events": args.max_events,
        "counts": counts,
        "electron_trigger_sf_product": {
            "minimum": etrig_min if counts["valid"] else None,
            "maximum": etrig_max if counts["valid"] else None,
        },
        "weighted_event_counts": {
            "electron_trigger_sf_off": sum_weight_no_etrig,
            "electron_trigger_sf_on": sum_weight_with_etrig,
            "relative_shift": relative_shift,
        },
        "legacy_Wsf_consistency": {
            "definition": (
                "Wsf == (Wsfl1 / (Wevt{})) ".format(prefiring_term)
                + "* SF_HLT2(e1) * SF_HLT2(e2)"
            ),
            "tolerance": 1.0e-9,
            "max_relative_difference": max_relative_wsf_difference,
        },
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))
    invalid_count = (
        counts["invalid_lepton_vectors"]
        + counts["nonfinite_input"]
        + counts["zero_or_nonfinite_map_sf"]
        + counts["wsf_consistency_failed"]
    )
    return 0 if counts["valid"] > 0 and invalid_count == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
