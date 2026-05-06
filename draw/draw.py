#!/usr/bin/env python3
import argparse
import math
import os
import sys
from typing import Dict, List, Tuple


DEFAULT_INPUT_DIR = os.environ.get(
    "LLGM_DRAW_INPUT_DIR",
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_drawSR/output",
)
DEFAULT_OUTPUT_DIR = os.environ.get("LLGM_DRAW_OUTPUT_DIR", "plots")


def load_hist(path: str, hist_name: str) -> Tuple[List[float], List[float], List[float]]:
    import uproot  # type: ignore
    import numpy as np

    with uproot.open(path) as f:
        if hist_name not in f:
            raise KeyError(f"Missing histogram {hist_name} in {path}")
        h = f[hist_name]
        values = h.values()
        edges = h.axis().edges()
        variances = h.variances()
        if variances is None:
            errors = np.sqrt(values)
        else:
            errors = np.sqrt(variances)
    return edges.tolist(), values.tolist(), errors.tolist()


def rebin(edges: List[float], values: List[float], errors: List[float], factor: int):
    import numpy as np

    if factor <= 1:
        return edges, values, errors
    n = len(values)
    new_n = n // factor
    if new_n == 0:
        return edges, values, errors
    trim = new_n * factor
    values = np.array(values[:trim])
    errors = np.array(errors[:trim])
    values = values.reshape(new_n, factor).sum(axis=1)
    errors = np.sqrt((errors.reshape(new_n, factor) ** 2).sum(axis=1))
    new_edges = [edges[i * factor] for i in range(new_n + 1)]
    return new_edges, values.tolist(), errors.tolist()


def add_hists(hists: List[Tuple[List[float], List[float], List[float]]]):
    import numpy as np

    edges = hists[0][0]
    values = np.zeros(len(hists[0][1]))
    errors2 = np.zeros(len(hists[0][2]))
    for _, vals, errs in hists:
        values += np.array(vals)
        errors2 += np.array(errs) ** 2
    return edges, values.tolist(), np.sqrt(errors2).tolist()


def ratio_hist(data_vals, data_errs, bkg_vals, bkg_errs):
    import numpy as np

    data_vals = np.array(data_vals)
    data_errs = np.array(data_errs)
    bkg_vals = np.array(bkg_vals)
    bkg_errs = np.array(bkg_errs)
    ratio = np.zeros_like(data_vals, dtype=float)
    err = np.zeros_like(data_vals, dtype=float)
    mask = bkg_vals > 0
    ratio[mask] = data_vals[mask] / bkg_vals[mask]
    with np.errstate(divide="ignore", invalid="ignore"):
        err[mask] = ratio[mask] * np.sqrt(
            (data_errs[mask] / data_vals[mask]) ** 2 + (bkg_errs[mask] / bkg_vals[mask]) ** 2
        )
    err[~mask] = 0.0
    err[np.isnan(err)] = 0.0
    return ratio.tolist(), err.tolist()


def step_xy(edges, values):
    import numpy as np

    x = np.repeat(edges, 2)[1:-1]
    y = np.repeat(values, 2)
    return x, y


def _y_tick_formatter(val, pos):
    if val <= 0:
        return ""
    exp = round(math.log10(val))
    if abs(val - 10**exp) / val > 1e-6:
        return ""
    if exp == 0:
        return "1"
    if exp == 1:
        return "10"
    return rf"$10^{{{exp}}}$"


def axis_title_and_range(var: str, filename: str, channel: str):
    if "_Mllgsf" in var or "_Mllg" in var:
        title = r"$M_{ee\gamma}$ (GeV)" if "Estar" in channel else r"$M_{\mu\mu\gamma}$ (GeV)"
        return title, (0, 3000)
    if "_Mll" in var and "_Mllg" not in var and "_Mllgsf" not in var:
        title = r"$M_{ee}$ (GeV)" if "Estar" in channel else r"$M_{\mu\mu}$ (GeV)"
        if "CR" in filename:
            return title, (60, 120)
        return title, (0, 3000)
    if "MlpMin" in var:
        title = r"$M_{e\gamma}^{min}$ (GeV)" if "Estar" in channel else r"$M_{\mu\gamma}^{min}$ (GeV)"
        return title, (0, 2000)
    if "MlpMax" in var:
        title = r"$M_{e\gamma}^{max}$ (GeV)" if "Estar" in channel else r"$M_{\mu\gamma}^{max}$ (GeV)"
        return title, (0, 2500)
    if "LePt1" in var:
        title = r"Leading e $p_{T}$ (GeV)" if "Estar" in channel else r"Leading $\mu$ $p_{T}$ (GeV)"
        return title, (0, 1500)
    if "LePt2" in var:
        title = r"Trailing e $p_{T}$ (GeV)" if "Estar" in channel else r"Trailing $\mu$ $p_{T}$ (GeV)"
        return title, (0, 1500)
    if "LeEta1" in var:
        title = r"Leading e $\eta$" if "Estar" in channel else r"Leading $\mu$ $\eta$"
        return title, (-2.6, 2.6)
    if "LeEta2" in var:
        title = r"Trailing e $\eta$" if "Estar" in channel else r"Trailing $\mu$ $\eta$"
        return title, (-2.6, 2.6)
    if "LePhi1" in var:
        title = r"Leading e $\phi$" if "Estar" in channel else r"Leading $\mu$ $\phi$"
        return title, (-3, 3)
    if "LePhi2" in var:
        title = r"Trailing e $\phi$" if "Estar" in channel else r"Trailing $\mu$ $\phi$"
        return title, (-3, 3)
    if "PhPt" in var:
        return r"Photon $p_{T}$ (GeV)", (0, 1500)
    if "PhEta" in var:
        return r"Photon $\eta$", (-2.6, 2.6)
    if "PhPhi" in var:
        return r"Photon $\phi$", (-3, 3)
    if "ver" in var:
        return "Vertices", (0, 50)
    return var, (None, None)


def rebin_factor(var: str, filename: str):
    if "Mllg" in var:
        return 5
    if "SR" in filename and "Mll" in var and "Mllg" not in var:
        return 50
    if "Pt" in var or "Mlp" in var:
        return 5
    return 1


def draw_one(variable_name: str, blind: bool, filename: str, channel: str, input_dir: str, output_dir: str):
    import numpy as np
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mticker
    import mplhep as hep  # type: ignore

    samples = ["Data", "ZG", "ZG_Pt130", "TTG", "WW", "WZ", "ZZ", "DY", "bkg"]
    hists: Dict[str, Tuple[List[float], List[float], List[float]]] = {}
    for sample in samples:
        path = os.path.join(
            input_dir, f"tuneP_{filename}_{sample}_{channel}.root"
        )
        edges, vals, errs = load_hist(path, variable_name)
        hists[sample] = (edges, vals, errs)

    # combine samples
    hists["ZG"] = add_hists([hists["ZG"], hists["ZG_Pt130"]])
    hists["WW"] = add_hists([hists["WW"], hists["WZ"], hists["ZZ"]])

    # rebin
    factor = rebin_factor(variable_name, filename)
    for key in ["Data", "ZG", "DY", "TTG", "WW", "bkg"]:
        edges, vals, errs = hists[key]
        hists[key] = rebin(edges, vals, errs, factor)

    edges, data_vals, data_errs = hists["Data"]
    _, zg_vals, zg_errs = hists["ZG"]
    _, dy_vals, dy_errs = hists["DY"]
    _, ttg_vals, ttg_errs = hists["TTG"]
    _, ww_vals, ww_errs = hists["WW"]
    _, bkg_vals, bkg_errs = hists["bkg"]

    total_edges, total_vals, total_errs = add_hists(
        [(edges, zg_vals, zg_errs), (edges, dy_vals, dy_errs), (edges, ttg_vals, ttg_errs), (edges, ww_vals, ww_errs)]
    )

    ratio_vals, ratio_errs = ratio_hist(data_vals, data_errs, total_vals, total_errs)

    if blind:
        for i in range(6, min(100, len(data_vals))):
            data_vals[i] = 0.0
            ratio_vals[i] = -1.0
            data_errs[i] = 0.0
            ratio_errs[i] = 0.0

    # axis titles and ranges
    x_title, x_range = axis_title_and_range(variable_name, filename, channel)

    hep.style.use("CMS")
    fig, (ax, rax) = plt.subplots(
        2, 1, figsize=(6, 7), gridspec_kw={"height_ratios": [3, 1], "hspace": 0.05}
    )
    ax.set_yscale("log")
    ax.set_ylabel("Events", fontsize=16)
    ax.tick_params(axis="both", which="both", labelsize=12)
    # Keep x tick labels only on the ratio panel to avoid overlap at the pad boundary.
    ax.tick_params(axis="x", which="both", labelbottom=False)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_y_tick_formatter))

    centers = 0.5 * (np.array(edges[:-1]) + np.array(edges[1:]))

    colors = {
        "ZG": "#66cc55",
        "DY": "#f1c40f",
        "TTG": "#d05c5c",
        "WW": "#5a5ad6",
    }
    stack_vals = [ww_vals, ttg_vals, dy_vals, zg_vals]
    stack_labels = [r"VV$\gamma$", r"t$\bar{t}\gamma$", "DY", r"Z$\gamma$"]
    stack_colors = [colors["WW"], colors["TTG"], colors["DY"], colors["ZG"]]
    hep.histplot(
        stack_vals,
        edges,
        stack=True,
        histtype="fill",
        color=stack_colors,
        label=stack_labels,
        ax=ax,
    )

    # bkg uncertainty band
    x_step, y_step = step_xy(edges, bkg_vals)
    _, y_err = step_xy(edges, bkg_errs)
    ax.fill_between(
        x_step,
        np.maximum(1e-9, y_step - y_err),
        y_step + y_err,
        facecolor="none",
        edgecolor="gray",
        hatch="///",
        linewidth=0.0,
        step="mid",
        label="bkg unc.",
    )

    bin_half_width = 0.5 * (np.array(edges[1:]) - np.array(edges[:-1]))
    ax.errorbar(
        centers,
        data_vals,
        xerr=bin_half_width,
        yerr=data_errs,
        fmt="o",
        color="black",
        markersize=4,
        linewidth=1,
        label="Data",
    )

    if x_range[0] is not None:
        ax.set_xlim(*x_range)
        rax.set_xlim(*x_range)
    ax.set_ylim(0.1, max(data_vals) * 100 if max(data_vals) > 0 else 1.0)

    # CMS text
    lumi = "41.5 fb$^{-1}$ (13 TeV)" if "2017" in filename else "59.7 fb$^{-1}$ (13 TeV)"
    ax.text(0.08, 0.90, "CMS", transform=ax.transAxes, fontsize=16, fontweight="bold")
    ax.text(0.08, 0.83, "Private Work", transform=ax.transAxes, fontsize=12, style="italic")
    ax.text(0.98, 1.02, lumi, transform=ax.transAxes, fontsize=12, ha="right")

    ax.legend(loc="upper right", fontsize=10, frameon=False)

    # ratio
    rax.axhline(1.0, color="red", linewidth=1)
    rax.tick_params(axis="both", which="both", labelsize=11)
    rax.errorbar(
        centers,
        ratio_vals,
        xerr=bin_half_width,
        yerr=ratio_errs,
        fmt="o",
        color="black",
        markersize=3,
        linewidth=1,
    )
    rax.set_ylabel("Data / bkg", fontsize=14)
    rax.set_xlabel(x_title, fontsize=16)
    rax.set_ylim(0.0, 2.0)
    # Keep ratio-pad y ticks readable (major only, no dense minors).
    rax.yaxis.set_major_locator(mticker.FixedLocator([0.0, 0.5, 1.0, 1.5, 2.0]))
    rax.yaxis.set_minor_locator(mticker.NullLocator())
    rax.grid(True, axis="both")

    # ratio band from bkg
    bkg_vals_arr = np.array(bkg_vals)
    bkg_errs_arr = np.array(bkg_errs)
    with np.errstate(divide="ignore", invalid="ignore"):
        rel_err = np.where(bkg_vals_arr != 0, bkg_errs_arr / bkg_vals_arr, 0.0)
    _, y_rel = step_xy(edges, rel_err)
    rax.fill_between(
        x_step,
        1.0 - y_rel,
        1.0 + y_rel,
        facecolor="none",
        edgecolor="gray",
        hatch="///",
        linewidth=0.0,
        step="mid",
    )

    year = filename[:4]
    region = filename[4:]
    if "_" in variable_name:
        _, var_name = variable_name.split("_", 1)
    else:
        var_name = variable_name
    out_dir = os.path.join(output_dir, region, f"{year}_{channel}")
    os.makedirs(out_dir, exist_ok=True)
    out_name = f"{var_name}.png"
    out_path = os.path.join(out_dir, out_name)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def build_jobs():
    vars_all = [
        "w5_Mllg",
        "w5_Mll",
        "w5_MlpMax",
        "w5_MlpMin",
        "w5_LePt1",
        "w5_LePt2",
        "w5_PhPt1",
        "w5_LeEta1",
        "w5_LeEta2",
        "w5_LePhi1",
        "w5_LePhi2",
        "w5_PhEta1",
        "w5_PhPhi1",
    ]
    jobs = []
    for year in ["2017", "2018"]:
        for region in ["CR", "SR"]:
            for channel in ["Estar", "Mustar"]:
                for var in vars_all:
                    blind = region == "SR" and var in [
                        "w5_Mllg",
                        "w5_Mll",
                        "w5_MlpMax",
                        "w5_MlpMin",
                        "w5_LePt1",
                        "w5_LePt2",
                        "w5_PhPt1",
                    ]
                    jobs.append((var, blind, f"{year}{region}", channel))
    return jobs


def render_progress(current: int, total: int, message: str, bar_width: int = 30):
    if total <= 0:
        total = 1
    frac = max(0.0, min(1.0, current / total))
    filled = int(bar_width * frac)
    bar = "#" * filled + "-" * (bar_width - filled)
    percent = int(frac * 100)
    sys.stdout.write(f"\r[{bar}] {percent:3d}% ({current}/{total}) {message}    ")
    sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(description="Python port of draw.cc")
    parser.add_argument(
        "--input-dir",
        default=DEFAULT_INPUT_DIR,
        help="Directory with tuneP_<year><region>_<sample>_<channel>.root files.",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for plots.",
    )
    parser.add_argument(
        "--jobs",
        nargs="*",
        help="Optional overrides: variable,blind,filename,channel (repeatable).",
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    if args.jobs:
        if len(args.jobs) % 4 != 0:
            raise ValueError("Jobs must be in groups of 4: var blind filename channel")
        jobs = []
        for i in range(0, len(args.jobs), 4):
            var = args.jobs[i]
            blind = args.jobs[i + 1].lower() == "true"
            fname = args.jobs[i + 2]
            channel = args.jobs[i + 3]
            jobs.append((var, blind, fname, channel))
    else:
        jobs = build_jobs()

    total = len(jobs)
    try:
        from tqdm import tqdm  # type: ignore
    except Exception:
        tqdm = None

    if tqdm is not None:
        pbar = tqdm(jobs, total=total, unit="plot", dynamic_ncols=True)
        for var, blind, fname, channel in pbar:
            pbar.set_postfix_str(f"{fname} {channel} {var}")
            draw_one(var, blind, fname, channel, args.input_dir, args.output_dir)
    else:
        render_progress(0, total, "starting")
        for idx, (var, blind, fname, channel) in enumerate(jobs, start=1):
            msg = f"{fname} {channel} {var} blind={blind}"
            draw_one(var, blind, fname, channel, args.input_dir, args.output_dir)
            render_progress(idx, total, msg)
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
