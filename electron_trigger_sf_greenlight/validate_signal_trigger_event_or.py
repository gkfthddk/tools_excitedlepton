#!/usr/bin/env python3
"""Compare the legacy and efficiency-OR electron-trigger SFs on signal trees."""

import csv
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import ROOT

from compare_trigger_leg_prescriptions import event_factors, load_maps


MASSES = list(range(250, 5001, 250)) + [5500, 6000]
SIGNAL_DIR = Path(
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
    "Analysis_SignalTree/output"
)
OUTPUT_DIR = Path("outputs/signal_trigger_event_or")
ASSIGNED_RELATIVE = {2017: 0.008, 2018: 0.015}
MAX_SHAPE_DIFFERENCE = 0.001
MIN_LEGACY_BIN_FRACTION = 0.001
MLLG_EDGES = np.linspace(0.0, 10000.0, 201)


def analyze_point(year, mass, seeded_maps, unseeded_maps):
    source_path = SIGNAL_DIR / f"Official{year}ULEstar_m{mass}.root"
    source = ROOT.TFile.Open(str(source_path), "READ")
    if not source or source.IsZombie():
        raise RuntimeError(f"Cannot open {source_path}")
    tree = source.Get("SSBMiniTree")
    if not tree:
        raise RuntimeError(f"SSBMiniTree is absent from {source_path}")
    tree_entries = int(tree.GetEntries())

    legacy_weights = []
    event_or_weights = []
    mllg_values = []
    invalid = 0
    negative_legacy_weights = 0
    electrons_above_499 = 0

    for entry in range(tree_entries):
        tree.GetEntry(entry)
        values = (
            float(tree.lep1_corrected_pt),
            float(tree.lep2_corrected_pt),
            float(tree.lep1_eta),
            float(tree.lep2_eta),
            float(tree.mllg),
            float(tree.Wsfl1),
            float(tree.Wpu),
        )
        if not all(math.isfinite(value) for value in values):
            invalid += 1
            continue
        pt1, pt2, eta1, eta2, mllg, wsfl1, wpu = values
        factors = event_factors(seeded_maps, unseeded_maps, eta1, eta2, pt1, pt2)
        legacy_factor = factors["legacy_unseeded_x_unseeded"]
        event_or_factor = factors["event_efficiency_or"]
        if legacy_factor <= 0.0 or not math.isfinite(event_or_factor):
            invalid += 1
            continue
        legacy_weight = wsfl1 * wpu
        event_or_weight = (legacy_weight / legacy_factor) * event_or_factor
        if not math.isfinite(legacy_weight) or not math.isfinite(event_or_weight):
            invalid += 1
            continue
        negative_legacy_weights += int(legacy_weight < 0.0)
        electrons_above_499 += int(pt1 > 499.0) + int(pt2 > 499.0)
        legacy_weights.append(legacy_weight)
        event_or_weights.append(event_or_weight)
        mllg_values.append(mllg)
    source.Close()

    legacy_weights = np.asarray(legacy_weights, dtype=float)
    event_or_weights = np.asarray(event_or_weights, dtype=float)
    mllg_values = np.asarray(mllg_values, dtype=float)
    legacy_yield = float(np.sum(legacy_weights))
    event_or_yield = float(np.sum(event_or_weights))
    if legacy_yield <= 0.0 or event_or_yield <= 0.0:
        raise RuntimeError(f"Non-positive signal yield in {source_path}")

    legacy_hist, _ = np.histogram(mllg_values, bins=MLLG_EDGES, weights=legacy_weights)
    event_or_hist, _ = np.histogram(
        mllg_values, bins=MLLG_EDGES, weights=event_or_weights
    )
    legacy_shape = legacy_hist / np.sum(legacy_hist)
    event_or_shape = event_or_hist / np.sum(event_or_hist)
    populated = legacy_shape >= MIN_LEGACY_BIN_FRACTION
    ratios = np.divide(
        event_or_shape,
        legacy_shape,
        out=np.full_like(event_or_shape, np.nan),
        where=populated,
    )
    finite = np.isfinite(ratios)
    maximum_shape_difference = (
        float(np.max(np.abs(ratios[finite] - 1.0))) if np.any(finite) else None
    )
    legacy_mean = float(np.average(mllg_values, weights=legacy_weights))
    event_or_mean = float(np.average(mllg_values, weights=event_or_weights))

    relative_yield_difference = event_or_yield / legacy_yield - 1.0
    return {
        "year": year,
        "mass_GeV": mass,
        "source_file": str(source_path),
        "tree_entries": tree_entries,
        "valid_entries": int(len(legacy_weights)),
        "invalid_entries": invalid,
        "negative_legacy_weight_entries": negative_legacy_weights,
        "electrons_above_499_GeV": electrons_above_499,
        "legacy_weighted_yield": legacy_yield,
        "event_or_weighted_yield": event_or_yield,
        "signed_relative_yield_difference": relative_yield_difference,
        "absolute_relative_yield_difference": abs(relative_yield_difference),
        "assigned_relative_uncertainty": ASSIGNED_RELATIVE[year],
        "yield_criterion_pass": abs(relative_yield_difference)
        < ASSIGNED_RELATIVE[year],
        "legacy_weighted_mllg_mean_GeV": legacy_mean,
        "event_or_weighted_mllg_mean_GeV": event_or_mean,
        "signed_relative_mllg_mean_difference": event_or_mean / legacy_mean - 1.0,
        "maximum_absolute_populated_bin_shape_ratio_minus_one": maximum_shape_difference,
        "populated_bins_compared": int(np.sum(finite)),
        "shape_criterion": MAX_SHAPE_DIFFERENCE,
        "shape_criterion_pass": maximum_shape_difference is not None
        and maximum_shape_difference < MAX_SHAPE_DIFFERENCE,
    }


def make_plot(rows, output_dir):
    mh.style.use("CMS")
    fig, (ax, sax) = plt.subplots(2, 1, figsize=(11, 9), sharex=True)
    fig.subplots_adjust(left=0.18, hspace=0.12)
    colors = {2017: "#2166ac", 2018: "#b2182b"}
    markers = {2017: "o", 2018: "s"}
    for year in (2017, 2018):
        selected = [row for row in rows if row["year"] == year]
        masses = np.asarray([row["mass_GeV"] for row in selected])
        yield_difference = 100.0 * np.asarray(
            [row["signed_relative_yield_difference"] for row in selected]
        )
        shape_difference = 100.0 * np.asarray(
            [
                row["maximum_absolute_populated_bin_shape_ratio_minus_one"]
                for row in selected
            ]
        )
        ax.plot(
            masses,
            yield_difference,
            color=colors[year],
            marker=markers[year],
            linewidth=2,
            label=str(year),
        )
        sax.plot(
            masses,
            shape_difference,
            color=colors[year],
            marker=markers[year],
            linewidth=2,
            label=str(year),
        )
    ax.axhline(0.0, color="black", linewidth=1)
    ax.set_ylabel("OR / legacy yield - 1 [%]", fontsize=20, labelpad=12)
    ax.legend(loc="best")
    sax.axhline(
        100.0 * MAX_SHAPE_DIFFERENCE,
        color="black",
        linestyle="--",
        linewidth=1.5,
        label="Predeclared 0.1% criterion",
    )
    sax.set_ylabel(
        "Max. populated-bin\nshape difference [%]", fontsize=20, labelpad=12
    )
    sax.set_xlabel(r"Signal mass $m_{\ell^*}$ [GeV]", fontsize=22)
    sax.legend(loc="best")
    mh.cms.label("Work in progress", data=False, com=13, fontsize=18, ax=ax)
    fig.savefig(output_dir / "signal_trigger_event_or_vs_legacy.png", dpi=180, bbox_inches="tight")
    fig.savefig(output_dir / "signal_trigger_event_or_vs_legacy.pdf", bbox_inches="tight")
    plt.close(fig)


def main():
    ROOT.gROOT.SetBatch(True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    map_sources = {}
    for year in (2017, 2018):
        seeded_path, seeded_maps = load_maps(str(year), "passingHLT1")
        unseeded_path, unseeded_maps = load_maps(str(year), "passingHLT2")
        map_sources[str(year)] = {
            "seeded": str(seeded_path),
            "unseeded": str(unseeded_path),
        }
        for mass in MASSES:
            rows.append(analyze_point(year, mass, seeded_maps, unseeded_maps))

    fieldnames = list(rows[0])
    with (OUTPUT_DIR / "masspoint_results.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    summaries = {}
    for year in (2017, 2018):
        selected = [row for row in rows if row["year"] == year]
        worst_yield = max(selected, key=lambda row: row["absolute_relative_yield_difference"])
        worst_shape = max(
            selected,
            key=lambda row: row["maximum_absolute_populated_bin_shape_ratio_minus_one"],
        )
        summaries[str(year)] = {
            "mass_points": len(selected),
            "maximum_absolute_relative_yield_difference": worst_yield[
                "absolute_relative_yield_difference"
            ],
            "maximum_yield_difference_mass_GeV": worst_yield["mass_GeV"],
            "assigned_relative_uncertainty": ASSIGNED_RELATIVE[year],
            "all_yield_criteria_pass": all(
                row["yield_criterion_pass"] for row in selected
            ),
            "maximum_absolute_populated_bin_shape_ratio_minus_one": worst_shape[
                "maximum_absolute_populated_bin_shape_ratio_minus_one"
            ],
            "maximum_shape_difference_mass_GeV": worst_shape["mass_GeV"],
            "shape_criterion": MAX_SHAPE_DIFFERENCE,
            "all_shape_criteria_pass": all(
                row["shape_criterion_pass"] for row in selected
            ),
            "invalid_entries": sum(row["invalid_entries"] for row in selected),
            "negative_legacy_weight_entries": sum(
                row["negative_legacy_weight_entries"] for row in selected
            ),
        }
    report = {
        "formula": "epsilon_event = S1*U2 + S2*U1 - S1*S2; SF = epsilon_data/epsilon_mc",
        "legacy_formula": "SF_U(e1)*SF_U(e2)",
        "signal_directory": str(SIGNAL_DIR),
        "map_sources": map_sources,
        "minimum_legacy_bin_fraction": MIN_LEGACY_BIN_FRACTION,
        "summaries": summaries,
        "overall_pass": all(
            summary["all_yield_criteria_pass"]
            and summary["all_shape_criteria_pass"]
            for summary in summaries.values()
        ),
    }
    (OUTPUT_DIR / "summary.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    make_plot(rows, OUTPUT_DIR)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
