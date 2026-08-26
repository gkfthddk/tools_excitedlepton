#!/usr/bin/env python3
"""Build electron-trigger-SF-off/on legacy CR data/background comparisons."""

import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import mplhep as mh
import numpy as np
import ROOT


LEGACY_BASE = Path("/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src")
DRAW_INPUT = LEGACY_BASE / "Analysis_drawSR" / "input"
MISSING_PREFIX = "/u/user/bobaekim/CMSSW_10_6_27/src/"
AVAILABLE_PREFIX = str(LEGACY_BASE) + "/"

COMPONENTS = {
    "DY": ("DY",),
    "ZG": ("ZG", "ZG_Pt130"),
    "TTG": ("TTG",),
    "VV": ("WW", "WZ", "ZZ"),
}

COLORS = {
    "DY": "#f6bd16",
    "ZG": "#56c94f",
    "TTG": "#cc5b5b",
    "VV": "#5353c6",
}

VARIABLES = {
    "LePt1": {
        "edges": np.linspace(0.0, 1500.0, 31),
        "xlabel": r"Leading electron $p_{\mathrm{T}}$ [GeV]",
    },
    "LePt2": {
        "edges": np.linspace(0.0, 1500.0, 31),
        "xlabel": r"Subleading electron $p_{\mathrm{T}}$ [GeV]",
    },
    "LeEta1": {
        "edges": np.linspace(-2.5, 2.5, 26),
        "xlabel": r"Leading electron $\eta$",
    },
    "LeEta2": {
        "edges": np.linspace(-2.5, 2.5, 26),
        "xlabel": r"Subleading electron $\eta$",
    },
    "Mllg": {
        "edges": np.linspace(0.0, 3000.0, 61),
        "xlabel": r"$m_{ee\gamma}$ [GeV]",
    },
}

EVENT_SF_EDGES = np.linspace(0.94, 1.08, 57)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", nargs="+", choices=("2017", "2018"), required=True)
    parser.add_argument(
        "--max-files-per-component",
        type=int,
        default=0,
        help="0 uses every file; positive values create a subset test",
    )
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--label", default="")
    return parser.parse_args()


def resolve_legacy_path(raw_path):
    path = Path(raw_path.strip())
    # The historical file lists point into another user's unreadable area.
    # Remap that known prefix before making any filesystem query.
    remapped = Path(str(path).replace(MISSING_PREFIX, AVAILABLE_PREFIX, 1))
    if remapped.is_file():
        return remapped
    if path == remapped and path.is_file():
        return path
    raise FileNotFoundError("Legacy skim file is missing: {}".format(raw_path.strip()))


def read_filelist(name, max_files):
    path = DRAW_INPUT / name
    if not path.is_file():
        raise FileNotFoundError("Legacy draw file list is missing: {}".format(path))
    files = [resolve_legacy_path(line) for line in path.read_text().splitlines() if line.strip()]
    return files[:max_files] if max_files > 0 else files


def list_name(year, component):
    if component == "Data":
        return (
            "tuneP_2017CRDoubleEG_Data_"
            if year == "2017"
            else "tuneP_2018CREGamma_Data_"
        )
    return "tuneP_{}CR_{}_Estar".format(year, component)


def load_sf_map(year):
    path = (
        LEGACY_BASE
        / "SF_official"
        / "UL{}_priNtuple_tagpt35TightID".format(year)
        / "tnpEleTrig"
        / "passingHLT2"
        / "egammaEffi.txt_EGM2D.root"
    )
    source = ROOT.TFile.Open(str(path), "READ")
    if not source or source.IsZombie():
        raise RuntimeError("Cannot open electron-trigger SF map: {}".format(path))
    source_histogram = source.Get("EGamma_SF2D")
    if not source_histogram:
        raise RuntimeError("EGamma_SF2D is absent from {}".format(path))
    histogram = source_histogram.Clone("EGamma_SF2D_{}".format(year))
    histogram.SetDirectory(0)
    source.Close()
    return path, histogram


def event_trigger_sf(eta1, eta2, pt1, pt2, histogram):
    xaxis = histogram.GetXaxis()
    yaxis = histogram.GetYaxis()
    result = np.empty(len(pt1), dtype=float)
    for index, (first_eta, second_eta, first_pt, second_pt) in enumerate(
        zip(eta1, eta2, pt1, pt2)
    ):
        first = histogram.GetBinContent(
            xaxis.FindBin(float(first_eta)),
            yaxis.FindBin(min(499.0, float(first_pt))),
        )
        second = histogram.GetBinContent(
            xaxis.FindBin(float(second_eta)),
            yaxis.FindBin(min(499.0, float(second_pt))),
        )
        result[index] = float(first) * float(second)
    return result


def empty_histograms():
    result = {}
    for name, definition in VARIABLES.items():
        size = len(definition["edges"]) - 1
        result[name] = {
            "sumw": np.zeros(size),
            "sumw2": np.zeros(size),
        }
    return result


def fill_histogram(target, values, weights, edges):
    target["sumw"] += np.histogram(values, bins=edges, weights=weights)[0]
    target["sumw2"] += np.histogram(values, bins=edges, weights=weights * weights)[0]


def read_sample(files, is_data, sf_payload):
    no_etrig = empty_histograms()
    with_etrig = empty_histograms()
    stats = {
        "files": len(files),
        "events": 0,
        "valid_events": 0,
        "invalid_events": 0,
        "electrons_above_499_GeV": 0,
        "sumw_no_etrig": 0.0,
        "sumw_with_etrig": 0.0,
    }
    event_sf_sumw = np.zeros(len(EVENT_SF_EDGES) - 1)
    event_sf_sumw2 = np.zeros(len(EVENT_SF_EDGES) - 1)

    _, sf_histogram = sf_payload

    for file_path in files:
        source = ROOT.TFile.Open(str(file_path), "READ")
        if not source or source.IsZombie():
            raise RuntimeError("Cannot open legacy mini tree: {}".format(file_path))
        tree = source.Get("SSBMiniTree")
        if not tree:
            raise RuntimeError("SSBMiniTree is absent from {}".format(file_path))

        values = {name: [] for name in VARIABLES}
        weight_no_values = []
        entries = int(tree.GetEntries())
        stats["events"] += entries
        for entry in range(entries):
            tree.GetEntry(entry)
            pts = tree.lepton_corrected_pt
            etas = tree.lepton_eta
            if len(pts) < 2 or len(etas) < 2:
                stats["invalid_events"] += 1
                continue
            pt1_value = float(pts[0])
            pt2_value = float(pts[1])
            eta1_value = float(etas[0])
            eta2_value = float(etas[1])
            mllg_value = float(tree.mllg)
            weight_no_value = 1.0 if is_data else float(tree.Wsfl1) * float(tree.Wpu)
            scalar_values = (
                pt1_value,
                pt2_value,
                eta1_value,
                eta2_value,
                mllg_value,
                weight_no_value,
            )
            if not all(math.isfinite(value) for value in scalar_values):
                stats["invalid_events"] += 1
                continue
            stats["electrons_above_499_GeV"] += int(pt1_value > 499.0) + int(
                pt2_value > 499.0
            )
            values["LePt1"].append(pt1_value)
            values["LePt2"].append(pt2_value)
            values["LeEta1"].append(eta1_value)
            values["LeEta2"].append(eta2_value)
            values["Mllg"].append(mllg_value)
            weight_no_values.append(weight_no_value)
        source.Close()

        if not weight_no_values:
            continue
        values = {name: np.asarray(content) for name, content in values.items()}
        weight_no = np.asarray(weight_no_values)
        if is_data:
            weight_on = weight_no
        else:
            etrig = event_trigger_sf(
                values["LeEta1"],
                values["LeEta2"],
                values["LePt1"],
                values["LePt2"],
                sf_histogram,
            )
            weight_on = weight_no * etrig

        finite = np.isfinite(weight_on)
        stats["invalid_events"] += int(np.sum(~finite))
        stats["valid_events"] += int(np.sum(finite))
        weight_no = weight_no[finite]
        weight_on = weight_on[finite]
        if not is_data:
            event_sf_sumw += np.histogram(
                etrig[finite], bins=EVENT_SF_EDGES, weights=weight_no
            )[0]
            event_sf_sumw2 += np.histogram(
                etrig[finite], bins=EVENT_SF_EDGES, weights=weight_no * weight_no
            )[0]
        stats["sumw_no_etrig"] += float(np.sum(weight_no))
        stats["sumw_with_etrig"] += float(np.sum(weight_on))
        for name, values_for_hist in values.items():
            edges = VARIABLES[name]["edges"]
            fill_histogram(no_etrig[name], values_for_hist[finite], weight_no, edges)
            fill_histogram(with_etrig[name], values_for_hist[finite], weight_on, edges)

    if not is_data:
        stats["event_sf_histogram"] = {
            "edges": EVENT_SF_EDGES.tolist(),
            "sumw": event_sf_sumw.tolist(),
            "sumw2": event_sf_sumw2.tolist(),
        }
        stats["weighted_mean_event_sf"] = (
            stats["sumw_with_etrig"] / stats["sumw_no_etrig"]
            if stats["sumw_no_etrig"]
            else None
        )
    return no_etrig, with_etrig, stats


def add_histograms(items, variable, field):
    return np.sum([item[variable][field] for item in items], axis=0)


def agreement_metrics(data, prediction, prediction_sumw2):
    valid = prediction > 0.0
    variance = data + prediction_sumw2
    valid &= variance > 0.0
    chi2 = float(np.sum((data[valid] - prediction[valid]) ** 2 / variance[valid]))
    return chi2, int(np.sum(valid))


def make_plot(year, variable, data_hist, background_no, background_on, output, label):
    definition = VARIABLES[variable]
    edges = definition["edges"]
    centers = 0.5 * (edges[:-1] + edges[1:])
    widths = np.diff(edges)
    order = ("VV", "TTG", "DY", "ZG")

    fig, (ax, rax, sax) = plt.subplots(
        3,
        1,
        figsize=(9, 9),
        sharex=True,
        gridspec_kw={"height_ratios": (3.2, 1, 0.8), "hspace": 0.05},
    )
    bottom = np.zeros_like(centers)
    for sample in order:
        values = background_on[sample][variable]["sumw"]
        ax.bar(
            centers,
            values,
            width=widths,
            bottom=bottom,
            color=COLORS[sample],
            label=sample,
            align="center",
            linewidth=0,
        )
        bottom += values

    total_no = add_histograms(background_no.values(), variable, "sumw")
    total_on = add_histograms(background_on.values(), variable, "sumw")
    total_on_sumw2 = add_histograms(background_on.values(), variable, "sumw2")
    data = data_hist[variable]["sumw"]
    data_error = np.sqrt(data_hist[variable]["sumw2"])

    ax.stairs(total_no, edges, color="black", linestyle="--", linewidth=1.5, label="MC, e-trigger SF off")
    ax.errorbar(centers, data, yerr=data_error, fmt="o", color="black", markersize=4, label="Data")
    ax.set_yscale("log")
    positive = np.concatenate((data[data > 0], total_on[total_on > 0]))
    if len(positive):
        ax.set_ylim(max(0.05, float(np.min(positive)) * 0.3), float(np.max(positive)) * 20.0)
    ax.set_ylabel("Events")
    ax.legend(ncol=2, fontsize=12)
    ax.text(0.03, 0.82, "Electron channel CR", transform=ax.transAxes)
    if label:
        ax.text(0.03, 0.75, label, transform=ax.transAxes, fontsize=11)

    ratio_on = np.divide(data, total_on, out=np.full_like(data, np.nan), where=total_on > 0)
    ratio_error = np.divide(data_error, total_on, out=np.zeros_like(data_error), where=total_on > 0)
    mc_relative = np.divide(
        np.sqrt(total_on_sumw2), total_on, out=np.zeros_like(total_on), where=total_on > 0
    )
    rax.fill_between(
        edges,
        np.r_[1.0 - mc_relative, 1.0 - mc_relative[-1]],
        np.r_[1.0 + mc_relative, 1.0 + mc_relative[-1]],
        step="post",
        color="0.75",
        label="MC stat.",
    )
    visible_data = (data > 0.0) & (total_on > 0.0)
    rax.errorbar(
        centers[visible_data],
        ratio_on[visible_data],
        yerr=ratio_error[visible_data],
        fmt="o",
        color="black",
        markersize=4,
        label="Data / MC (SF on)",
    )
    rax.axhline(1.0, color="black", linewidth=1)
    rax.set_ylim(0.0, 2.0)
    rax.set_ylabel("Data / MC", fontsize=18)
    rax.legend(ncol=2, fontsize=9, loc="upper right")

    sf_response = np.divide(
        total_on,
        total_no,
        out=np.full_like(total_on, np.nan),
        where=(total_no > 0.0) & (total_on > 0.0),
    )
    sax.plot(
        centers,
        sf_response,
        color="#b2182b",
        linewidth=1.8,
        drawstyle="steps-mid",
    )
    sax.axhline(1.0, color="black", linewidth=1)
    sax.set_ylim(0.94, 1.03)
    sax.set_ylabel("MC on / off", fontsize=18)
    sax.set_xlabel(definition["xlabel"])

    mh.cms.label(
        "Work in progress",
        data=True,
        year=year,
        lumi=41.5 if year == "2017" else 59.7,
        com=13,
        fontsize=18,
        ax=ax,
    )
    fig.savefig(output.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    chi2_on, bins_on = agreement_metrics(data, total_on, total_on_sumw2)
    total_no_sumw2 = add_histograms(background_no.values(), variable, "sumw2")
    chi2_off, bins_off = agreement_metrics(data, total_no, total_no_sumw2)
    return {
        "data": float(np.sum(data)),
        "mc_no_etrig": float(np.sum(total_no)),
        "mc_with_etrig": float(np.sum(total_on)),
        "data_over_mc_no_etrig": float(np.sum(data) / np.sum(total_no)) if np.sum(total_no) else None,
        "data_over_mc_with_etrig": float(np.sum(data) / np.sum(total_on)) if np.sum(total_on) else None,
        "pearson_like_chi2_no_etrig": chi2_off,
        "bins_no_etrig": bins_off,
        "pearson_like_chi2_with_etrig": chi2_on,
        "bins_with_etrig": bins_on,
    }


def make_event_sf_plot(year, component_stats, output):
    total = np.zeros(len(EVENT_SF_EDGES) - 1)
    total_sumw2 = np.zeros(len(EVENT_SF_EDGES) - 1)
    total_off = 0.0
    total_on = 0.0
    for samples in component_stats.values():
        for sample in samples:
            histogram = sample["event_sf_histogram"]
            total += np.asarray(histogram["sumw"])
            total_sumw2 += np.asarray(histogram["sumw2"])
            total_off += sample["sumw_no_etrig"]
            total_on += sample["sumw_with_etrig"]

    integral = np.sum(total)
    density = total / integral if integral else total
    density_error = np.sqrt(total_sumw2) / integral if integral else total_sumw2
    centers = 0.5 * (EVENT_SF_EDGES[:-1] + EVENT_SF_EDGES[1:])
    weighted_mean = total_on / total_off if total_off else float("nan")

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.stairs(density, EVENT_SF_EDGES, fill=True, color="#3b78b5", alpha=0.55)
    ax.errorbar(
        centers,
        density,
        yerr=density_error,
        fmt="none",
        color="#24557f",
        linewidth=1,
    )
    ax.axvline(1.0, color="black", linestyle="--", linewidth=1.5, label="SF = 1")
    ax.axvline(
        weighted_mean,
        color="#b2182b",
        linewidth=2,
        label="Weighted mean = {:.4f}".format(weighted_mean),
    )
    ax.set_xlim(EVENT_SF_EDGES[0], EVENT_SF_EDGES[-1])
    ax.set_xlabel(r"Event electron-trigger SF, $SF(e_1)\,SF(e_2)$")
    ax.set_ylabel("Weighted fraction / bin")
    ax.legend(loc="upper right", fontsize=12)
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


def main():
    args = parse_args()
    ROOT.gROOT.SetBatch(True)
    mh.style.use("CMS")
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "scope": "subset_test" if args.max_files_per_component > 0 else "full_CR",
        "max_files_per_component": args.max_files_per_component,
        "label": args.label,
        "years": {},
    }
    rows = []

    for year in args.years:
        sf_payload = load_sf_map(year)
        data_files = read_filelist(list_name(year, "Data"), args.max_files_per_component)
        data_no, _, data_stats = read_sample(data_files, True, sf_payload)
        background_no = {}
        background_on = {}
        component_stats = {}
        for group, components in COMPONENTS.items():
            group_no = empty_histograms()
            group_on = empty_histograms()
            group_stats = []
            for component in components:
                files = read_filelist(list_name(year, component), args.max_files_per_component)
                sample_no, sample_on, stats = read_sample(files, False, sf_payload)
                group_stats.append({"component": component, **stats})
                for variable in VARIABLES:
                    for field in ("sumw", "sumw2"):
                        group_no[variable][field] += sample_no[variable][field]
                        group_on[variable][field] += sample_on[variable][field]
            background_no[group] = group_no
            background_on[group] = group_on
            component_stats[group] = group_stats

        metrics = {}
        for variable in VARIABLES:
            stem = output_dir / "{}_CR_{}_electron_trigger_sf_comparison".format(year, variable)
            metrics[variable] = make_plot(
                year,
                variable,
                data_no,
                background_no,
                background_on,
                stem,
                args.label,
            )
            rows.append({"year": year, "variable": variable, **metrics[variable]})

        report["years"][year] = {
            "sf_map": str(sf_payload[0]),
            "data": data_stats,
            "background_components": component_stats,
            "metrics": metrics,
        }
        make_event_sf_plot(
            year,
            component_stats,
            output_dir / "{}_event_electron_trigger_sf".format(year),
        )

    (output_dir / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    with (output_dir / "summary.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("Wrote {}".format(output_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
