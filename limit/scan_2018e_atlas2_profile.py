#!/usr/bin/env python3
"""Run a focused 2018e Atlas-curvature profile scan on the v5 data workspace."""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import replace
from pathlib import Path

from rebuild_dimensionless_background_workspaces import (
    DEFAULT_PRODUCTION,
    background_model_specs,
    domain_corner_audit,
    import_root,
    make_pdf,
)


DEFAULT_OUTPUT = DEFAULT_PRODUCTION / "atlas2_profile_2018e_m1000"


def floating_parameter(parameters, specs, base_name: str):
    for variable, spec in zip(parameters, specs):
        if spec.base_name == base_name:
            return variable
    raise RuntimeError(f"missing parameter: {base_name}")


def clamp(value: float, lower: float, upper: float) -> float:
    margin = 1.0e-6 * max(1.0, upper - lower)
    return min(max(value, lower + margin), upper - margin)


def minimize(ROOT, nll, strategy: int, run_hesse: bool):
    minimizer = ROOT.RooMinimizer(nll)
    minimizer.setMinimizerType("Minuit2")
    minimizer.setPrintLevel(-1)
    minimizer.setStrategy(strategy)
    minimizer.setOffsetting(True)
    status = int(minimizer.migrad())
    hesse_status = int(minimizer.hesse()) if run_hesse else -1
    result = minimizer.save()
    return status, hesse_status, result


def run_unconditional_fit(
    ROOT,
    nll,
    atlas1,
    atlas2,
    lower: float,
    upper: float,
    atlas1_seed: float,
    atlas2_seed: float,
    strategy: int,
) -> dict[str, float | int]:
    atlas2.setConstant(False)
    atlas2.setRange(lower, upper)
    starts = (
        clamp(atlas2_seed, lower, upper),
        lower + 0.1 * (upper - lower),
        lower + 0.5 * (upper - lower),
        lower + 0.9 * (upper - lower),
    )
    attempts = []
    for start in starts:
        atlas1.setVal(atlas1_seed)
        atlas2.setVal(start)
        status, _, result = minimize(ROOT, nll, strategy, run_hesse=False)
        attempts.append(
            {
                "status": status,
                "cov_qual": int(result.covQual()) if result else -999,
                "nll": float(nll.getVal()),
                "atlas_1": float(atlas1.getVal()),
                "atlas_2": float(atlas2.getVal()),
            }
        )
    valid = [
        row
        for row in attempts
        if row["status"] == 0 and math.isfinite(float(row["nll"]))
    ]
    best = min(valid or attempts, key=lambda row: float(row["nll"]))

    atlas1.setVal(float(best["atlas_1"]))
    atlas2.setVal(float(best["atlas_2"]))
    status, hesse_status, result = minimize(ROOT, nll, strategy, run_hesse=True)
    correlation = math.nan
    if result:
        correlation = float(result.correlation(atlas1.GetName(), atlas2.GetName()))
    return {
        "lower": lower,
        "upper": upper,
        "status": status,
        "hesse_status": hesse_status,
        "cov_qual": int(result.covQual()) if result else -999,
        "edm": float(result.edm()) if result else math.nan,
        "nll": float(nll.getVal()),
        "atlas_1": float(atlas1.getVal()),
        "atlas_2": float(atlas2.getVal()),
        "atlas_1_error": float(atlas1.getError()),
        "atlas_2_error": float(atlas2.getError()),
        "correlation": correlation,
        "at_lower_bound": int(
            abs(float(atlas2.getVal()) - lower) <= 1.0e-4 * (upper - lower)
        ),
    }


def run_profile_point(ROOT, nll, atlas1, atlas2, value: float, atlas1_seed: float, strategy: int):
    atlas2.setVal(value)
    atlas2.setConstant(True)
    atlas1.setVal(atlas1_seed)
    status, _, result = minimize(ROOT, nll, strategy, run_hesse=False)
    return {
        "atlas_2": value,
        "atlas_1": float(atlas1.getVal()),
        "nll": float(nll.getVal()),
        "status": status,
        "cov_qual": int(result.covQual()) if result else -999,
        "edm": float(result.edm()) if result else math.nan,
    }


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def plot_profile(path: Path, rows: list[dict[str, object]], best_atlas2: float) -> None:
    import matplotlib.pyplot as plt

    x = [float(row["atlas_2"]) for row in rows]
    y = [float(row["delta_2nll"]) for row in rows]
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.plot(x, y, marker="o", markersize=3, linewidth=1.2, color="black")
    ax.axhline(1.0, color="#d62728", linestyle="--", linewidth=1.0, label=r"$\Delta(2\mathrm{NLL})=1$")
    ax.axvline(0.2, color="#1f77b4", linestyle=":", linewidth=1.2, label="current lower bound")
    ax.axvline(best_atlas2, color="#2ca02c", linestyle="--", linewidth=1.0, label="profile minimum")
    ax.set_xlabel(r"$\mathrm{atlas}_2$")
    ax.set_ylabel(r"$\Delta(2\mathrm{NLL})$")
    ax.set_title("2018e data, Atlas profile, M1000 workspace")
    ax.set_ylim(bottom=0.0)
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mass", type=int, default=1000)
    parser.add_argument(
        "--input",
        type=Path,
        help="Override the v5 2018e input workspace",
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--scan-min", type=float, default=-0.5)
    parser.add_argument("--scan-max", type=float, default=0.5)
    parser.add_argument("--scan-step", type=float, default=0.025)
    parser.add_argument("--strategy", type=int, choices=(0, 1, 2), default=1)
    args = parser.parse_args()

    if args.mass <= 0:
        parser.error("--mass must be positive")
    if not args.scan_min < args.scan_max or args.scan_step <= 0:
        parser.error("scan bounds and step are inconsistent")

    source = args.input or (
        DEFAULT_PRODUCTION / "shape_workspaces_v5" / "2018e" / f"workspace18e{args.mass}.root"
    )
    if not source.is_file():
        raise RuntimeError(f"missing source workspace: {source}")

    ROOT = import_root()
    handle = ROOT.TFile.Open(str(source), "READ")
    workspace = handle.Get("workspace") if handle else None
    if not workspace:
        raise RuntimeError(f"missing RooWorkspace 'workspace': {source}")
    data = workspace.data("data")
    obs = workspace.var("mllg") or workspace.var("Mllg")
    if not data or not obs:
        raise RuntimeError(f"missing data or mass observable: {source}")

    atlas = next(spec for spec in background_model_specs(args.mass, obs.GetName()) if spec.name == "atlas")
    broad_parameters = tuple(
        replace(parameter, initial=0.0, minimum=args.scan_min, maximum=1.8)
        if parameter.base_name == "atlas_2"
        else parameter
        for parameter in atlas.parameters
    )
    atlas = replace(atlas, parameters=broad_parameters)
    pdf, parameters, _ = make_pdf(ROOT, obs, atlas, "2018_eeg")
    atlas1 = floating_parameter(parameters, atlas.parameters, "atlas_1")
    atlas2 = floating_parameter(parameters, atlas.parameters, "atlas_2")
    nll = pdf.createNLL(data, ROOT.RooFit.Offset(True), ROOT.RooFit.Optimize(2))

    atlas1_spec = next(parameter for parameter in atlas.parameters if parameter.base_name == "atlas_1")
    atlas2_spec = next(parameter for parameter in atlas.parameters if parameter.base_name == "atlas_2")
    range_rows = []
    for label, lower in (
        ("current", 0.2),
        ("zero", 0.0),
        ("negative_0p2", -0.2),
        ("negative_0p5", -0.5),
    ):
        row = run_unconditional_fit(
            ROOT,
            nll,
            atlas1,
            atlas2,
            lower,
            1.8,
            atlas1_spec.initial,
            atlas2_spec.initial,
            args.strategy,
        )
        range_spec = replace(
            atlas,
            parameters=tuple(
                replace(parameter, minimum=lower, maximum=1.8)
                if parameter.base_name == "atlas_2"
                else parameter
                for parameter in atlas.parameters
            ),
        )
        domain_ok, domain_log_min, domain_log_max = domain_corner_audit(
            range_spec, args.mass, 7.5
        )
        row.update(
            {
                "domain_corners_ok": int(domain_ok),
                "domain_log_min": domain_log_min,
                "domain_log_max": domain_log_max,
            }
        )
        row = {"range_label": label, **row}
        range_rows.append(row)

    broad_best = range_rows[-1]
    atlas2.setRange(args.scan_min, 1.8)
    count = int(round((args.scan_max - args.scan_min) / args.scan_step))
    values = [args.scan_min + index * args.scan_step for index in range(count + 1)]
    profile_rows = [
        run_profile_point(
            ROOT,
            nll,
            atlas1,
            atlas2,
            value,
            float(broad_best["atlas_1"]),
            args.strategy,
        )
        for value in values
    ]
    finite_nll = [float(row["nll"]) for row in profile_rows if math.isfinite(float(row["nll"]))]
    if not finite_nll:
        raise RuntimeError("profile scan produced no finite NLL values")
    minimum = min(finite_nll)
    for row in profile_rows:
        row["delta_2nll"] = 2.0 * (float(row["nll"]) - minimum)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    range_path = args.output_dir / "atlas2_range_fits.tsv"
    profile_path = args.output_dir / "atlas2_profile.tsv"
    plot_path = args.output_dir / "atlas2_profile.pdf"
    write_tsv(range_path, range_rows)
    write_tsv(profile_path, profile_rows)
    best_profile = min(profile_rows, key=lambda row: float(row["nll"]))
    plot_profile(plot_path, profile_rows, float(best_profile["atlas_2"]))

    print(f"Source: {source}")
    for row in range_rows:
        print(
            f"{row['range_label']}: atlas_2={float(row['atlas_2']):.6g}, "
            f"atlas_1={float(row['atlas_1']):.6g}, NLL={float(row['nll']):.6f}, "
            f"status={row['status']}, covQual={row['cov_qual']}, "
            f"corr={float(row['correlation']):.4f}, boundary={row['at_lower_bound']}"
        )
    print(
        f"Profile minimum on grid: atlas_2={float(best_profile['atlas_2']):.6g}, "
        f"atlas_1={float(best_profile['atlas_1']):.6g}"
    )
    print(f"Wrote {range_path}")
    print(f"Wrote {profile_path}")
    print(f"Wrote {plot_path}")
    handle.Close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
