#!/usr/bin/env python3
import argparse
import os
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(REPO_DIR))


def load_theory_points():
    from utils.datacard_builder import KFACTOR_BY_MASS, XSEC_LO_PB_BY_MASS

    rows = []
    for mass, sigma_lo_pb in sorted(XSEC_LO_PB_BY_MASS.items()):
        kfactor = KFACTOR_BY_MASS[mass]
        sigma_nlo_fb = sigma_lo_pb * 1000.0 * kfactor
        rows.append((mass, sigma_lo_pb, kfactor, sigma_nlo_fb))
    return rows


def write_table(rows, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w") as handle:
        handle.write("# Source: utils/datacard_builder.py XSEC_LO_PB_BY_MASS and KFACTOR_BY_MASS\n")
        handle.write("# Status: repo-derived working input; provenance must be verified before final AN use\n")
        handle.write("# Benchmark: Lambda = 10 TeV, 13 TeV pp, sigma_NLO_fb = sigma_LO_pb * 1000 * kfactor\n")
        handle.write("curve mass_GeV sigma_LO_pb kfactor sigma_NLO_fb\n")
        for mass, sigma_lo_pb, kfactor, sigma_nlo_fb in rows:
            handle.write(
                f"Lambda10 {mass:d} {sigma_lo_pb:.6e} {kfactor:.6g} {sigma_nlo_fb:.6e}\n"
            )


def draw_plot(rows, output, title):
    os.environ.setdefault("MPLCONFIGDIR", f"/tmp/matplotlib-{os.getuid()}")

    import matplotlib.pyplot as plt

    output.parent.mkdir(parents=True, exist_ok=True)
    masses = [row[0] for row in rows]
    sigma_lo_fb = [row[1] * 1000.0 for row in rows]
    kfactors = [row[2] for row in rows]
    sigma_nlo_fb = [row[3] for row in rows]

    fig, (ax_xsec, ax_kfactor) = plt.subplots(
        2,
        1,
        figsize=(7.4, 7.2),
        sharex=True,
        gridspec_kw={"height_ratios": [2.4, 1.0], "hspace": 0.05},
    )
    ax_xsec.plot(masses, sigma_lo_fb, "o--", color="#4c78a8", label="LO")
    ax_xsec.plot(masses, sigma_nlo_fb, "o-", color="#d62728", label="NLO")
    ax_xsec.set_yscale("log")
    ax_xsec.set_ylabel(r"$\sigma \cdot B$ [fb]")
    ax_xsec.set_title(title)
    ax_xsec.grid(True, which="both", linestyle=":", linewidth=0.8, alpha=0.7)
    ax_xsec.legend(frameon=False, loc="best")

    ax_kfactor.plot(masses, kfactors, "o-", color="#2ca02c")
    ax_kfactor.set_xlabel(r"$M_{\ell^*}$ [GeV]")
    ax_kfactor.set_ylabel("k-factor")
    ax_kfactor.grid(True, which="both", linestyle=":", linewidth=0.8, alpha=0.7)
    ax_kfactor.set_xlim(min(masses) - 100, max(masses) + 100)

    fig.savefig(output, dpi=200, bbox_inches="tight")


def main():
    parser = argparse.ArgumentParser(
        description="Build the Lambda=10 TeV theory cross-section table and plot from repo constants."
    )
    parser.add_argument(
        "--table-output",
        default="limit/theory_xsec_lambda10.tsv",
        help="Output TSV table path.",
    )
    parser.add_argument(
        "--plot-output",
        default="limit/plots/theory_xsec_lambda10.png",
        help="Output theory plot path.",
    )
    parser.add_argument(
        "--title",
        default=r"Theory cross section, $\Lambda=10$ TeV",
        help="Plot title.",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Only write the TSV table.",
    )
    args = parser.parse_args()

    rows = load_theory_points()
    write_table(rows, Path(args.table_output))
    print(f"Wrote table to {args.table_output}")

    if not args.no_plot:
        draw_plot(rows, Path(args.plot_output), args.title)
        print(f"Wrote plot to {args.plot_output}")


if __name__ == "__main__":
    main()
