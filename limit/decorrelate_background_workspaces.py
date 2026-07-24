#!/usr/bin/env python3
"""Clone signal workspaces with year/channel-specific background parameters."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


BACKGROUND_PARAMETERS = (
    "dijet_0",
    "dijet_1",
    "vv_0",
    "vv_1",
    "vv_2",
    "atlas_0",
    "atlas_1",
    "atlas_2",
)


def import_root():
    try:
        import ROOT  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "PyROOT is required. Enter the CMSSW runtime before running this script."
        ) from exc
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    return ROOT


def workspace_files(directory: Path, year: str, tag: str) -> list[tuple[int, Path]]:
    pattern = re.compile(rf"workspace{year[-2:]}{tag}(\d+)\.root$")
    files = []
    for path in directory.glob(f"workspace{year[-2:]}{tag}*.root"):
        match = pattern.fullmatch(path.name)
        if match:
            files.append((int(match.group(1)), path))
    return sorted(files)


def clone_workspace(ROOT, source: Path, output: Path, suffix: str) -> None:
    input_file = ROOT.TFile.Open(str(source), "READ")
    if not input_file or input_file.IsZombie():
        raise RuntimeError(f"Cannot open input workspace: {source}")
    win = input_file.Get("workspace")
    if not win:
        raise RuntimeError(f"No RooWorkspace named workspace in {source}")

    data = win.data("data")
    signal = win.pdf("signal")
    background = win.pdf("roomultipdf")
    norm = win.var("roomultipdf_norm")
    if not all((data, signal, background, norm)):
        raise RuntimeError(f"Missing data/signal/background/norm object in {source}")

    wout = ROOT.RooWorkspace("workspace", "workspace")
    if wout.Import(data):
        raise RuntimeError(f"Failed to import data from {source}")
    if wout.Import(signal, ROOT.RooFit.RecycleConflictNodes()):
        raise RuntimeError(f"Failed to import signal from {source}")
    if wout.Import(norm):
        raise RuntimeError(f"Failed to import background norm from {source}")
    if wout.Import(
        background,
        ROOT.RooFit.RenameAllVariablesExcept(suffix, "mllg"),
        ROOT.RooFit.RecycleConflictNodes(),
    ):
        raise RuntimeError(f"Failed to import renamed background from {source}")

    expected_category = f"pdf_index_{suffix}"
    if not wout.cat(expected_category):
        raise RuntimeError(f"Missing renamed category {expected_category} in {source}")
    for name in BACKGROUND_PARAMETERS:
        renamed = f"{name}_{suffix}"
        if not wout.var(renamed):
            raise RuntimeError(f"Missing renamed parameter {renamed} in {source}")
    if wout.cat("pdf_index"):
        raise RuntimeError(f"Unsuffixed pdf_index remains in {source}")

    output.parent.mkdir(parents=True, exist_ok=True)
    output_file = ROOT.TFile.Open(str(output), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"Cannot create output workspace: {output}")
    wout.Write()
    output_file.Close()
    input_file.Close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", choices=("eeg", "mmg"), required=True)
    parser.add_argument("--input-2017", type=Path, required=True)
    parser.add_argument("--input-2018", type=Path, required=True)
    parser.add_argument("--output-2017", type=Path, required=True)
    parser.add_argument("--output-2018", type=Path, required=True)
    args = parser.parse_args()

    ROOT = import_root()
    tag = "e" if args.channel == "eeg" else "m"
    total = 0
    for year, input_dir, output_dir in (
        ("2017", args.input_2017, args.output_2017),
        ("2018", args.input_2018, args.output_2018),
    ):
        files = workspace_files(input_dir, year, tag)
        if not files:
            raise RuntimeError(f"No {year} {args.channel} workspaces in {input_dir}")
        suffix = f"{year}_{args.channel}"
        for _, source in files:
            clone_workspace(ROOT, source, output_dir / source.name, suffix)
            total += 1
        print(f"{year} {args.channel}: wrote {len(files)} workspaces to {output_dir}")

    print(f"Wrote {total} background-decorrelated workspaces")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
