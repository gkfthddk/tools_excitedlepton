#!/usr/bin/env python3
"""Validate v6 candidate workspaces and cards against the p7p5 background model."""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
from pathlib import Path

try:
    from .rebuild_dimensionless_background_workspaces import (
        BASIS_NAME,
        ATLAS2_BOUND_POLICY,
        DEFAULT_2018E_ATLAS2_MIN,
        DEFAULT_ATLAS2_MIN,
        DEFAULT_PRODUCTION,
        DIJET_BOUND_POLICY,
        YEAR_CHANNELS,
        background_model_specs,
        import_root,
        parse_masses,
        source_files,
    )
except ImportError:
    from rebuild_dimensionless_background_workspaces import (
        BASIS_NAME,
        ATLAS2_BOUND_POLICY,
        DEFAULT_2018E_ATLAS2_MIN,
        DEFAULT_ATLAS2_MIN,
        DEFAULT_PRODUCTION,
        DIJET_BOUND_POLICY,
        YEAR_CHANNELS,
        background_model_specs,
        import_root,
        parse_masses,
        source_files,
    )


FULL_MASS_GRID = set(range(250, 5001, 250)) | {5500, 6000}


def arg_names(argset) -> set[str]:
    return {item.GetName() for item in argset}


def validate_workspace(
    ROOT,
    path: Path,
    source: Path,
    mass: int,
    suffix: str,
    pivot: float,
    atlas2_min: float,
) -> None:
    handle = ROOT.TFile.Open(str(path), "READ")
    source_handle = ROOT.TFile.Open(str(source), "READ")
    if not handle or handle.IsZombie() or not source_handle or source_handle.IsZombie():
        raise RuntimeError(f"cannot open workspace pair: {path}, {source}")
    workspace = handle.Get("workspace")
    source_workspace = source_handle.Get("workspace")
    if not workspace or not source_workspace:
        raise RuntimeError(f"missing RooWorkspace in {path} or {source}")

    basis = handle.Get("background_basis")
    dijet_bound_policy = handle.Get("dijet_bound_policy")
    atlas2_bound_policy = handle.Get("atlas2_bound_policy")
    pivot_metadata = handle.Get("orthogonal_dijet_pivot_gev")
    atlas2_min_metadata = handle.Get("atlas2_min")
    if not basis or basis.GetTitle() != BASIS_NAME:
        raise RuntimeError(f"missing or incorrect background_basis metadata: {path}")
    if not dijet_bound_policy or dijet_bound_policy.GetTitle() != DIJET_BOUND_POLICY:
        raise RuntimeError(f"missing or incorrect Dijet bound policy metadata: {path}")
    if not atlas2_bound_policy or atlas2_bound_policy.GetTitle() != ATLAS2_BOUND_POLICY:
        raise RuntimeError(f"missing or incorrect Atlas2 bound policy metadata: {path}")
    if not pivot_metadata or not math.isclose(float(pivot_metadata.GetVal()), pivot):
        raise RuntimeError(f"missing or incorrect pivot metadata: {path}")
    if not atlas2_min_metadata or not math.isclose(
        float(atlas2_min_metadata.GetVal()), atlas2_min, rel_tol=0.0, abs_tol=1.0e-12
    ):
        raise RuntimeError(f"missing or incorrect Atlas2 minimum metadata: {path}")

    required_pdfs = ("signal", "roomultipdf", "dijet2", "vv2", "atlas2")
    if any(not workspace.pdf(name) for name in required_pdfs):
        raise RuntimeError(f"missing required PDF in {path}")
    if not workspace.cat(f"pdf_index_{suffix}"):
        raise RuntimeError(f"missing decorrelated pdf index in {path}")

    for name in (f"vv_0_{suffix}", f"atlas_0_{suffix}"):
        variable = workspace.var(name)
        if not variable or not variable.isConstant() or not math.isclose(variable.getVal(), 10.0):
            raise RuntimeError(f"endpoint is not fixed to 10: {path}:{name}")
    for base in ("dijet_0", "dijet_1", "vv_1", "vv_2", "atlas_1", "atlas_2"):
        variable = workspace.var(f"{base}_{suffix}")
        if not variable or variable.isConstant():
            raise RuntimeError(f"missing or fixed shape parameter: {path}:{base}_{suffix}")
    atlas2 = workspace.var(f"atlas_2_{suffix}")
    if not math.isclose(atlas2.getMin(), atlas2_min, rel_tol=0.0, abs_tol=1.0e-12):
        raise RuntimeError(f"incorrect Atlas2 minimum in workspace: {path}")
    for spec in background_model_specs(mass, pivot_gev=pivot, atlas2_min=atlas2_min):
        for parameter in spec.parameters:
            variable = workspace.var(f"{parameter.base_name}_{suffix}")
            if parameter.constant:
                if not variable.isConstant() or not math.isclose(
                    variable.getVal(), parameter.initial, rel_tol=0.0, abs_tol=1.0e-12
                ):
                    raise RuntimeError(
                        f"incorrect fixed parameter in workspace: {path}:{variable.GetName()}"
                    )
                continue
            if variable.isConstant() or not math.isclose(
                variable.getMin(), parameter.minimum, rel_tol=0.0, abs_tol=1.0e-12
            ) or not math.isclose(
                variable.getMax(), parameter.maximum, rel_tol=0.0, abs_tol=1.0e-12
            ):
                raise RuntimeError(
                    f"incorrect parameter range in workspace: {path}:{variable.GetName()}"
                )

    data = workspace.data("data")
    source_data = source_workspace.data("data")
    norm = workspace.var("roomultipdf_norm")
    source_norm = source_workspace.var("roomultipdf_norm")
    if not all((data, source_data, norm, source_norm)):
        raise RuntimeError(f"missing copied data or normalization in {path}")
    if data.numEntries() != source_data.numEntries() or not math.isclose(
        float(data.sumEntries()), float(source_data.sumEntries()), rel_tol=0.0, abs_tol=1.0e-9
    ):
        raise RuntimeError(f"data changed relative to v5 source: {path}")
    if not math.isclose(norm.getVal(), source_norm.getVal(), rel_tol=0.0, abs_tol=1.0e-12):
        raise RuntimeError(f"background normalization changed relative to v5 source: {path}")

    signal_vars = arg_names(workspace.pdf("signal").getVariables())
    source_signal_vars = arg_names(source_workspace.pdf("signal").getVariables())
    if signal_vars != source_signal_vars:
        raise RuntimeError(f"signal dependency set changed relative to v5 source: {path}")
    handle.Close()
    source_handle.Close()


def validate_report(
    path: Path,
    selected: list[str],
    masses: set[int],
    atlas2_min_2018e: float = DEFAULT_2018E_ATLAS2_MIN,
) -> None:
    if not path.is_file():
        raise RuntimeError(f"missing audit report: {path}")
    rows = list(csv.DictReader(path.open(), delimiter="\t"))
    expected = len(selected) * len(masses) * 3
    if len(rows) != expected:
        raise RuntimeError(f"audit rows: expected {expected}, found {len(rows)}")
    if any(row["status"] != "ok" for row in rows):
        raise RuntimeError("background fit/domain audit contains failures")
    for row in rows:
        expected_atlas2_min = (
            atlas2_min_2018e
            if row["suffix"] == "2018_eeg"
            else DEFAULT_ATLAS2_MIN
        )
        try:
            actual_atlas2_min = float(row["atlas2_min"])
        except (KeyError, ValueError) as exc:
            raise RuntimeError("audit is missing a valid Atlas2 minimum") from exc
        if not math.isclose(
            actual_atlas2_min,
            expected_atlas2_min,
            rel_tol=0.0,
            abs_tol=1.0e-12,
        ):
            raise RuntimeError(
                f"incorrect Atlas2 minimum for {row['suffix']}: {actual_atlas2_min}"
            )
    expected_keys = {
        (f"{year_channel[:4]}_{YEAR_CHANNELS[year_channel][1]}", mass, model)
        for year_channel in selected
        for mass in masses
        for model in ("dijet", "vv", "atlas")
    }
    actual_keys = {
        (row["suffix"], int(row["mass"]), row["model"])
        for row in rows
    }
    if actual_keys != expected_keys:
        raise RuntimeError("audit year-channel, mass, or model coverage is incomplete")


def merge_audit_parts(
    parts_dir: Path,
    output: Path,
    selected: list[str],
    masses: set[int],
) -> None:
    expected_paths = [
        parts_dir / f"{year_channel}_{mass}.tsv"
        for year_channel in selected
        for mass in sorted(masses)
    ]
    missing = [path for path in expected_paths if not path.is_file()]
    if missing:
        preview = ", ".join(str(path) for path in missing[:5])
        raise RuntimeError(f"missing {len(missing)} audit parts: {preview}")

    rows = []
    fieldnames = None
    for path in expected_paths:
        with path.open() as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if fieldnames is None:
                fieldnames = reader.fieldnames
            elif reader.fieldnames != fieldnames:
                raise RuntimeError(f"audit header mismatch: {path}")
            part_rows = list(reader)
        if len(part_rows) != 3:
            raise RuntimeError(f"expected 3 family rows in {path}, found {len(part_rows)}")
        rows.extend(part_rows)

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + ".tmp")
    with temporary.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, output)
    print(f"Merged {len(expected_paths)} audit parts into {len(rows)} rows: {output}")


def validate_cards(cards_base: Path, combined_base: Path, masses: set[int]) -> None:
    for channel, tags in {"eeg": ("17e", "18e"), "mmg": ("17m", "18m")}.items():
        card_dir = cards_base / channel
        combined_dir = combined_base / channel
        expected_year_cards = {
            card_dir / f"y{year}{channel}_{mass}.txt"
            for year in (2017, 2018)
            for mass in masses
        }
        expected_combined = {
            combined_dir / f"combine_{channel}_{mass}.txt" for mass in masses
        }
        if not all(path.is_file() for path in expected_year_cards | expected_combined):
            raise RuntimeError(f"missing v6 candidate cards for {channel}")
        for mass in masses:
            text = (combined_dir / f"combine_{channel}_{mass}.txt").read_text()
            if "shape_workspaces_v6_candidate" not in text or "shape_workspaces_v5" in text:
                raise RuntimeError(f"incorrect workspace generation in {channel} M{mass}")
            for year in (2017, 2018):
                suffix = f"{year}_{channel}"
                for base in ("dijet_0", "dijet_1", "vv_1", "vv_2", "atlas_1", "atlas_2"):
                    if not re.search(rf"^{base}_{suffix}\s+flatParam\s*$", text, re.MULTILINE):
                        raise RuntimeError(f"missing flatParam {base}_{suffix} in {channel} M{mass}")
                for base in ("vv_0", "atlas_0"):
                    if re.search(rf"^{base}_{suffix}\s+flatParam\s*$", text, re.MULTILINE):
                        raise RuntimeError(f"fixed endpoint floated in {channel} M{mass}")
                if not re.search(rf"^pdf_index_{suffix}\s+discrete\s*$", text, re.MULTILINE):
                    raise RuntimeError(f"missing discrete index {suffix} in {channel} M{mass}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace-base", type=Path, default=DEFAULT_PRODUCTION / "shape_workspaces_v6_candidate_atlas2m0p2")
    parser.add_argument("--source-base", type=Path, default=DEFAULT_PRODUCTION / "shape_workspaces_v5")
    parser.add_argument("--cards-base", type=Path, default=DEFAULT_PRODUCTION / "cards_v6_candidate_atlas2m0p2")
    parser.add_argument("--combined-base", type=Path, default=DEFAULT_PRODUCTION / "combined_v6_candidate_atlas2m0p2")
    parser.add_argument("--report", type=Path)
    parser.add_argument(
        "--audit-parts-dir",
        type=Path,
        help="Merge per-job YEAR_CHANNEL_MASS.tsv files before validation",
    )
    parser.add_argument("--year-channel", action="append", choices=tuple(YEAR_CHANNELS))
    parser.add_argument("--masses", type=parse_masses)
    parser.add_argument("--pivot-gev", type=float, default=7.5)
    parser.add_argument("--atlas2-min-2018e", type=float, default=DEFAULT_2018E_ATLAS2_MIN)
    parser.add_argument("--skip-cards", action="store_true")
    args = parser.parse_args()
    if not math.isfinite(args.atlas2_min_2018e) or args.atlas2_min_2018e >= 1.0:
        parser.error("--atlas2-min-2018e must be finite and below the Atlas seed")

    selected = args.year_channel or list(YEAR_CHANNELS)
    masses = args.masses or FULL_MASS_GRID
    report = args.report or args.workspace_base / "background_fit_domain_audit.tsv"
    if args.audit_parts_dir:
        merge_audit_parts(args.audit_parts_dir, report, selected, masses)
    validate_report(report, selected, masses, args.atlas2_min_2018e)

    ROOT = import_root()
    count = 0
    for year_channel in selected:
        _, _, tag = YEAR_CHANNELS[year_channel]
        suffix = f"{year_channel[:4]}_{YEAR_CHANNELS[year_channel][1]}"
        atlas2_min = (
            args.atlas2_min_2018e
            if year_channel == "2018e"
            else DEFAULT_ATLAS2_MIN
        )
        outputs = source_files(args.workspace_base / year_channel, tag, masses)
        sources = dict(source_files(args.source_base / year_channel, tag, masses))
        if {mass for mass, _ in outputs} != masses or set(sources) != masses:
            raise RuntimeError(f"workspace mass grid mismatch for {year_channel}")
        for mass, output in outputs:
            validate_workspace(
                ROOT,
                output,
                sources[mass],
                mass,
                suffix,
                args.pivot_gev,
                atlas2_min,
            )
            count += 1

    if not args.skip_cards:
        if set(selected) != set(YEAR_CHANNELS):
            raise RuntimeError("card validation requires all four year-channel combinations")
        validate_cards(args.cards_base, args.combined_base, masses)
    print(f"Validated {count} v6 candidate workspaces and {'no cards' if args.skip_cards else 'both card channels'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
