#!/usr/bin/env python3
"""Summarize full, low-side, shoulder, and tail pulls for fixed-tail fits."""

from __future__ import annotations

import argparse
import csv
import importlib.util
from pathlib import Path

import numpy as np
import ROOT


REGIONS = ("low", "high_shoulder", "far_tail", "high_total", "full")


def load_signal_tools(tools_dir: Path):
    path = tools_dir / "limit" / "plot_legacy_final_signal_shapes.py"
    spec = importlib.util.spec_from_file_location("signal_shape_tools", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def weighted_q84_and_mode(
    tree_path: Path, edges: np.ndarray, observed: np.ndarray
) -> tuple[float, float]:
    root_file = ROOT.TFile.Open(str(tree_path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {tree_path}")
    tree = root_file.Get("SSBMiniTree")
    arrays = ROOT.RDataFrame(tree).AsNumpy(["mllg", "Wpu"])
    values = np.asarray(arrays["mllg"], dtype=float)
    weights = np.asarray(arrays["Wpu"], dtype=float)
    root_file.Close()

    selected = (values >= edges[0]) & (values <= edges[-1]) & np.isfinite(weights)
    values = values[selected]
    weights = weights[selected]
    if np.any(weights < 0.0):
        raise RuntimeError(f"negative Wpu is not supported: {tree_path}")
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])
    q84 = float(np.interp(0.84 * cumulative[-1], cumulative, values[order]))
    centers = 0.5 * (edges[:-1] + edges[1:])
    mode = float(centers[np.argmax(observed / np.diff(edges))])
    return q84, mode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument(
        "--tail-mode", choices=("fixed_tail", "fixed_n"), default="fixed_tail"
    )
    parser.add_argument("--expected-attempts", type=int, default=10)
    args = parser.parse_args()

    tools_dir = Path(__file__).resolve().parents[2]
    signal_tools = load_signal_tools(tools_dir)
    signal_tree_dir = Path(
        "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
        "Analysis_SignalTree/output"
    )
    attempts = read_tsv(args.run_dir / "attempts_combined.tsv")
    if len(attempts) != args.expected_attempts or any(
        row["tail_mode"] != args.tail_mode for row in attempts
    ):
        raise RuntimeError(
            f"expected {args.expected_attempts} {args.tail_mode} attempts"
        )

    metrics: list[dict[str, object]] = []
    groups: dict[tuple[str, int], list[dict[str, object]]] = {}
    for row in attempts:
        groups.setdefault((row["year_channel"], int(row["mass_GeV"])), []).append(row)

    comparison: list[dict[str, object]] = []
    for (label, mass), rows in sorted(groups.items()):
        year, channel = label[:2], label[2:]
        tree_path = signal_tree_dir / f"Official20{year}UL{channel}_m{mass}.root"
        fit_min = float(rows[0]["fit_min_GeV"])
        fit_max = float(rows[0]["fit_max_GeV"])
        edges = np.linspace(fit_min, fit_max, 51)
        centers = 0.5 * (edges[:-1] + edges[1:])
        observed, errors = signal_tools.current_mc_counts(tree_path, edges)
        q84, mode = weighted_q84_and_mode(tree_path, edges, observed)
        definitions = {
            "low": centers < mode,
            "high_shoulder": (centers >= mode) & (centers <= q84),
            "far_tail": centers > q84,
            "high_total": centers >= mode,
            "full": np.ones_like(centers, dtype=bool),
        }
        grid = np.linspace(fit_min, fit_max, max(int(fit_max - fit_min) + 1, 2001))
        by_seed: dict[str, dict[str, object]] = {}
        for row in rows:
            parameters = {
                "mean": float(row["mean"]),
                "sigma": float(row["sigma"]),
                "alpha": float(row["alpha"]),
                "n": float(row["n"]),
                "Gauss-mean": 0.0,
                "Gsigma": float(row["Gsigma"]),
            }
            density = signal_tools.stable_signal_pdf(grid, parameters)
            expected = signal_tools.expected_bin_counts(
                grid, density, edges, float(observed.sum())
            )
            valid = np.isfinite(errors) & (errors > 0.0) & np.isfinite(expected)
            pull2 = np.full_like(observed, np.nan, dtype=float)
            pull2[valid] = ((observed[valid] - expected[valid]) / errors[valid]) ** 2
            result: dict[str, object] = {
                "year_channel": label,
                "mass_GeV": mass,
                "tail_candidate": row["seed"],
                "fit_min_GeV": fit_min,
                "fit_max_GeV": fit_max,
                "mc_mode_bin_center_GeV": mode,
                "mc_q84_GeV": q84,
            }
            for region, region_mask in definitions.items():
                chosen = valid & region_mask
                result[f"{region}_mean_pull2"] = float(np.mean(pull2[chosen]))
            metrics.append(result)
            by_seed[row["seed"]] = result

        final = by_seed["final"]
        legacy = by_seed["legacy"]
        comparison_row: dict[str, object] = {
            "year_channel": label,
            "mass_GeV": mass,
        }
        for region in REGIONS:
            final_value = float(final[f"{region}_mean_pull2"])
            legacy_value = float(legacy[f"{region}_mean_pull2"])
            comparison_row[f"final_{region}_mean_pull2"] = final_value
            comparison_row[f"legacy_{region}_mean_pull2"] = legacy_value
            comparison_row[f"final_over_legacy_{region}"] = final_value / legacy_value
        comparison.append(comparison_row)

    write_tsv(args.run_dir / "region_metrics.tsv", metrics)
    write_tsv(args.run_dir / "region_comparison.tsv", comparison)
    print("year-channel mass  shoulder final/legacy  high-side final/legacy")
    for row in comparison:
        print(
            f"{row['year_channel']:>12} {row['mass_GeV']:>4}  "
            f"{row['final_over_legacy_high_shoulder']:>21.4f}  "
            f"{row['final_over_legacy_high_total']:>22.4f}"
        )
    print(f"Wrote {args.run_dir / 'region_comparison.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
