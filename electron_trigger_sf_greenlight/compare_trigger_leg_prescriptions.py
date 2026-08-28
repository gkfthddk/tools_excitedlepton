#!/usr/bin/env python3
"""Compare legacy and diagnostic seeded/unseeded trigger-SF products in the CR.

This script intentionally stops at simple role-assignment diagnostics.  The
assignment-average result is not claimed to be the physical event-level SF;
that requires a documented seeded/unseeded event-efficiency prescription.
"""

import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import ROOT

from make_cr_comparison import COMPONENTS, LEGACY_BASE, VARIABLES, list_name, read_filelist


PRESCRIPTIONS = (
    "sf_off",
    "legacy_unseeded_x_unseeded",
    "event_efficiency_or",
    "seeded_leading_x_unseeded_subleading",
    "unseeded_leading_x_seeded_subleading",
    "assignment_average_diagnostic",
)

PLOT_VARIABLES = ("LePt1", "LeEta1", "Mllg")
# Suppress ratios in bins carrying less than 0.1% of the legacy weighted total.
# Those bins contain too little simulated yield for a leg-prescription ratio to
# be a useful visual diagnostic.
MIN_LEGACY_BIN_FRACTION = 1.0e-3

PLOT_STYLES = {
    "legacy_unseeded_x_unseeded": {
        "label": r"Legacy: $U(e_1)U(e_2)$",
        "color": "black",
        "linestyle": "-",
    },
    "event_efficiency_or": {
        "label": "Event-efficiency OR",
        "color": "#762a83",
        "linestyle": (0, (5, 1, 1, 1)),
    },
    "seeded_leading_x_unseeded_subleading": {
        "label": r"$S(e_{\mathrm{lead}})U(e_{\mathrm{sub}})$",
        "color": "#2166ac",
        "linestyle": "--",
    },
    "unseeded_leading_x_seeded_subleading": {
        "label": r"$U(e_{\mathrm{lead}})S(e_{\mathrm{sub}})$",
        "color": "#b2182b",
        "linestyle": ":",
    },
    "assignment_average_diagnostic": {
        "label": "Assignment average (diagnostic)",
        "color": "#4d9221",
        "linestyle": "-.",
    },
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", nargs="+", choices=("2017", "2018"), required=True)
    parser.add_argument("--max-files-per-component", type=int, default=0)
    parser.add_argument("--output-dir", required=True)
    return parser.parse_args()


def load_maps(year, flag):
    path = (
        LEGACY_BASE
        / "SF_official"
        / "UL{}_priNtuple_tagpt35TightID".format(year)
        / "tnpEleTrig"
        / flag
        / "egammaEffi.txt_EGM2D.root"
    )
    source = ROOT.TFile.Open(str(path), "READ")
    if not source or source.IsZombie():
        raise RuntimeError("Cannot open {}".format(path))
    histograms = {}
    for name in ("EGamma_SF2D", "EGamma_EffData2D", "EGamma_EffMC2D"):
        original = source.Get(name)
        if not original:
            raise RuntimeError("{} is absent from {}".format(name, path))
        histogram = original.Clone("{}_{}_{}".format(name, year, flag))
        histogram.SetDirectory(0)
        histograms[name] = histogram
    source.Close()
    return path, histograms


def lookup(histogram, eta, pt):
    return float(
        histogram.GetBinContent(
            histogram.GetXaxis().FindBin(float(eta)),
            histogram.GetYaxis().FindBin(min(499.0, float(pt))),
        )
    )


def event_factors(seed_maps, unseed_maps, eta1, eta2, pt1, pt2):
    seed1 = lookup(seed_maps["EGamma_SF2D"], eta1, pt1)
    seed2 = lookup(seed_maps["EGamma_SF2D"], eta2, pt2)
    unseed1 = lookup(unseed_maps["EGamma_SF2D"], eta1, pt1)
    unseed2 = lookup(unseed_maps["EGamma_SF2D"], eta2, pt2)
    event_efficiencies = {}
    for sample, histogram_name in (
        ("data", "EGamma_EffData2D"),
        ("mc", "EGamma_EffMC2D"),
    ):
        seeded_1 = lookup(seed_maps[histogram_name], eta1, pt1)
        seeded_2 = lookup(seed_maps[histogram_name], eta2, pt2)
        unseeded_1 = lookup(unseed_maps[histogram_name], eta1, pt1)
        unseeded_2 = lookup(unseed_maps[histogram_name], eta2, pt2)
        event_efficiencies[sample] = (
            seeded_1 * unseeded_2
            + seeded_2 * unseeded_1
            - seeded_1 * seeded_2
        )
    if event_efficiencies["mc"] <= 0.0:
        raise ValueError("Non-positive MC event efficiency")
    factors = {
        "sf_off": 1.0,
        "legacy_unseeded_x_unseeded": unseed1 * unseed2,
        "event_efficiency_or": (
            event_efficiencies["data"] / event_efficiencies["mc"]
        ),
        "seeded_leading_x_unseeded_subleading": seed1 * unseed2,
        "unseeded_leading_x_seeded_subleading": unseed1 * seed2,
    }
    factors["assignment_average_diagnostic"] = 0.5 * (
        factors["seeded_leading_x_unseeded_subleading"]
        + factors["unseeded_leading_x_seeded_subleading"]
    )
    return factors


def empty_histograms():
    return {
        prescription: {
            variable: np.zeros(len(VARIABLES[variable]["edges"]) - 1)
            for variable in PLOT_VARIABLES
        }
        for prescription in PRESCRIPTIONS
    }


def read_mc(files, seed_maps, unseed_maps):
    sums = {name: 0.0 for name in PRESCRIPTIONS}
    sums2 = {name: 0.0 for name in PRESCRIPTIONS}
    stats = {
        "files": len(files),
        "events": 0,
        "valid_events": 0,
        "invalid_events": 0,
        "electrons_above_499_GeV": 0,
    }
    histograms = empty_histograms()
    for path in files:
        source = ROOT.TFile.Open(str(path), "READ")
        if not source or source.IsZombie():
            raise RuntimeError("Cannot open {}".format(path))
        tree = source.Get("SSBMiniTree")
        if not tree:
            raise RuntimeError("SSBMiniTree is absent from {}".format(path))
        stats["events"] += int(tree.GetEntries())
        for entry in range(int(tree.GetEntries())):
            tree.GetEntry(entry)
            pts = tree.lepton_corrected_pt
            etas = tree.lepton_eta
            if len(pts) < 2 or len(etas) < 2:
                stats["invalid_events"] += 1
                continue
            inputs = (
                float(pts[0]),
                float(pts[1]),
                float(etas[0]),
                float(etas[1]),
                float(tree.Wsfl1),
                float(tree.Wpu),
            )
            if not all(math.isfinite(value) for value in inputs):
                stats["invalid_events"] += 1
                continue
            pt1, pt2, eta1, eta2, wsfl1, wpu = inputs
            mllg = float(tree.mllg)
            if not math.isfinite(mllg):
                stats["invalid_events"] += 1
                continue
            stats["electrons_above_499_GeV"] += int(pt1 > 499.0) + int(pt2 > 499.0)
            base_weight = wsfl1 * wpu
            try:
                factors = event_factors(
                    seed_maps, unseed_maps, eta1, eta2, pt1, pt2
                )
            except ValueError:
                stats["invalid_events"] += 1
                continue
            weights = {name: base_weight * factor for name, factor in factors.items()}
            if not all(math.isfinite(value) for value in weights.values()):
                stats["invalid_events"] += 1
                continue
            stats["valid_events"] += 1
            for name, weight in weights.items():
                sums[name] += weight
                sums2[name] += weight * weight
                values = {"LePt1": pt1, "LeEta1": eta1, "Mllg": mllg}
                for variable, value in values.items():
                    edges = VARIABLES[variable]["edges"]
                    index = int(np.searchsorted(edges, value, side="right") - 1)
                    if 0 <= index < len(edges) - 1:
                        histograms[name][variable][index] += weight
        source.Close()
    return sums, sums2, histograms, stats


def read_data_count(files):
    count = 0
    for path in files:
        source = ROOT.TFile.Open(str(path), "READ")
        if not source or source.IsZombie():
            raise RuntimeError("Cannot open {}".format(path))
        tree = source.Get("SSBMiniTree")
        if not tree:
            raise RuntimeError("SSBMiniTree is absent from {}".format(path))
        count += int(tree.GetEntries())
        source.Close()
    return count


def add_histograms(target, source):
    for prescription in PRESCRIPTIONS:
        for variable in PLOT_VARIABLES:
            target[prescription][variable] += source[prescription][variable]


def make_shape_plot(year, variable, histograms, output):
    edges = VARIABLES[variable]["edges"]
    legacy = histograms["legacy_unseeded_x_unseeded"][variable]
    legacy_integral = float(np.sum(legacy))
    if legacy_integral <= 0.0:
        raise RuntimeError("Empty legacy histogram for {} {}".format(year, variable))
    legacy_shape = legacy / legacy_integral
    populated = legacy_shape >= MIN_LEGACY_BIN_FRACTION

    fig, (ax, rax) = plt.subplots(
        2,
        1,
        figsize=(9, 8),
        sharex=True,
        gridspec_kw={"height_ratios": (3.1, 1.2), "hspace": 0.05},
    )
    ratios = []
    for prescription, style in PLOT_STYLES.items():
        values = histograms[prescription][variable]
        integral = float(np.sum(values))
        shape = values / integral if integral > 0.0 else np.zeros_like(values)
        ax.stairs(
            shape,
            edges,
            label=style["label"],
            color=style["color"],
            linestyle=style["linestyle"],
            linewidth=2,
        )
        if prescription == "legacy_unseeded_x_unseeded":
            continue
        ratio = np.divide(
            shape,
            legacy_shape,
            out=np.full_like(shape, np.nan),
            where=populated,
        )
        ratios.append(ratio[np.isfinite(ratio)])
        rax.stairs(
            ratio,
            edges,
            label=style["label"],
            color=style["color"],
            linestyle=style["linestyle"],
            linewidth=2,
        )

    ax.set_yscale("log")
    positive = legacy_shape[legacy_shape > 0.0]
    if len(positive):
        ax.set_ylim(max(1.0e-6, float(np.min(positive)) * 0.25), float(np.max(positive)) * 8.0)
    ax.set_ylabel("Unit-normalized MC")
    ax.legend(fontsize=11, loc="best")

    rax.axhline(1.0, color="black", linewidth=1)
    finite_ratios = np.concatenate(ratios) if ratios else np.asarray([1.0])
    finite_ratios = finite_ratios[np.isfinite(finite_ratios)]
    if len(finite_ratios):
        extent = max(abs(float(np.min(finite_ratios)) - 1.0), abs(float(np.max(finite_ratios)) - 1.0))
        extent = min(max(1.2 * extent, 0.01), 0.15)
        rax.set_ylim(1.0 - extent, 1.0 + extent)
    rax.set_ylabel("Candidate / legacy")
    rax.set_xlabel(VARIABLES[variable]["xlabel"])
    rax.text(
        0.98,
        0.08,
        r"Ratio shown for legacy bin fraction $\geq 10^{-3}$",
        transform=rax.transAxes,
        fontsize=9,
        ha="right",
        va="bottom",
    )

    mh.cms.label(
        "Work in progress",
        data=False,
        year=year,
        com=13,
        fontsize=18,
        ax=ax,
    )
    fig.savefig(output.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    shape_metrics = {}
    for prescription in PLOT_STYLES:
        if prescription == "legacy_unseeded_x_unseeded":
            continue
        values = histograms[prescription][variable]
        shape = values / np.sum(values)
        ratio = np.divide(
            shape,
            legacy_shape,
            out=np.full_like(shape, np.nan),
            where=populated,
        )
        finite = np.isfinite(ratio)
        shape_metrics[prescription] = {
            "maximum_absolute_shape_ratio_minus_one": (
                float(np.max(np.abs(ratio[finite] - 1.0))) if np.any(finite) else None
            ),
            "bins_compared": int(np.sum(finite)),
        }
    return shape_metrics


def main():
    args = parse_args()
    ROOT.gROOT.SetBatch(True)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "scope": "full_CR" if args.max_files_per_component == 0 else "subset_test",
        "max_files_per_component": args.max_files_per_component,
        "prescription_status": {
            "legacy_unseeded_x_unseeded": "implemented legacy reference",
            "event_efficiency_or": (
                "diagnostic ratio of data/MC event efficiencies; "
                "epsilon_event = S1*U2 + S2*U1 - S1*S2"
            ),
            "seeded_leading_x_unseeded_subleading": "role-assignment diagnostic",
            "unseeded_leading_x_seeded_subleading": "role-assignment diagnostic",
            "assignment_average_diagnostic": "arithmetic diagnostic, not an approved event SF",
        },
        "shape_ratio_minimum_legacy_bin_fraction": MIN_LEGACY_BIN_FRACTION,
        "years": {},
    }
    rows = []

    for year in args.years:
        seed_path, seed_maps = load_maps(year, "passingHLT1")
        unseed_path, unseed_maps = load_maps(year, "passingHLT2")
        data_files = read_filelist(list_name(year, "Data"), args.max_files_per_component)
        data_count = read_data_count(data_files)
        totals = {name: 0.0 for name in PRESCRIPTIONS}
        totals2 = {name: 0.0 for name in PRESCRIPTIONS}
        total_histograms = empty_histograms()
        components_report = {}
        for group, components in COMPONENTS.items():
            group_sums = {name: 0.0 for name in PRESCRIPTIONS}
            group_sums2 = {name: 0.0 for name in PRESCRIPTIONS}
            group_histograms = empty_histograms()
            samples = []
            for component in components:
                files = read_filelist(list_name(year, component), args.max_files_per_component)
                sums, sums2, histograms, stats = read_mc(
                    files, seed_maps, unseed_maps
                )
                samples.append({"component": component, "weighted_counts": sums, **stats})
                add_histograms(group_histograms, histograms)
                for name in PRESCRIPTIONS:
                    group_sums[name] += sums[name]
                    group_sums2[name] += sums2[name]
            components_report[group] = {
                "samples": samples,
                "weighted_counts": group_sums,
            }
            for name in PRESCRIPTIONS:
                totals[name] += group_sums[name]
                totals2[name] += group_sums2[name]
            add_histograms(total_histograms, group_histograms)

        metrics = {}
        off = totals["sf_off"]
        legacy = totals["legacy_unseeded_x_unseeded"]
        for name in PRESCRIPTIONS:
            prediction = totals[name]
            metrics[name] = {
                "mc_weighted_count": prediction,
                "mc_stat_error": math.sqrt(totals2[name]),
                "relative_to_sf_off": prediction / off - 1.0 if off else None,
                "relative_to_legacy": prediction / legacy - 1.0 if legacy else None,
                "data_over_mc": data_count / prediction if prediction else None,
            }
            rows.append({"year": year, "prescription": name, **metrics[name]})

        shape_metrics = {}
        for variable in PLOT_VARIABLES:
            stem = output_dir / "{}_{}_trigger_leg_shape_comparison".format(year, variable)
            shape_metrics[variable] = make_shape_plot(
                year, variable, total_histograms, stem
            )

        report["years"][year] = {
            "seeded_map": str(seed_path),
            "unseeded_map": str(unseed_path),
            "data_count": data_count,
            "background_components": components_report,
            "metrics": metrics,
            "shape_metrics": shape_metrics,
        }

    (output_dir / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    with (output_dir / "summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({year: report["years"][year]["metrics"] for year in args.years}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
