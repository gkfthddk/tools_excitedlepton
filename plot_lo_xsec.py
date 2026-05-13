#!/usr/bin/env python3
import argparse
import math
import os
from pathlib import Path


XSEC_UNCERTAINTIES_PB = {
    250: 9.826e-05,
    500: 5.564e-05,
    750: 3.165e-05,
    1000: 2.738e-05,
    1250: 1.760e-05,
    1500: 1.099e-05,
    1750: 6.990e-06,
    2000: 4.518e-06,
    2250: 2.867e-06,
    2500: 1.875e-06,
    2750: 1.188e-06,
    3000: 7.674e-07,
    3250: 4.969e-07,
    3500: 3.235e-07,
    3750: 2.119e-07,
    4000: 1.421e-07,
    4250: 8.838e-08,
    4750: 3.829e-08,
    5000: 2.458e-08,
    5500: 1.055e-08,
    6000: 4.295e-09,
}


def load_xsec_table():
    from utils.datacard_builder import XSEC_LO_PB_BY_MASS

    items = sorted(XSEC_LO_PB_BY_MASS.items())
    masses = [m for m, _ in items]
    xsecs = [x for _, x in items]
    errs = [XSEC_UNCERTAINTIES_PB.get(m, math.nan) for m in masses]
    return masses, xsecs, errs


def main():
    parser = argparse.ArgumentParser(
        description="Plot the LO cross section table versus signal mass."
    )
    parser.add_argument(
        "--output",
        default="plots/lo_xsec_vs_mass.png",
        help="Output plot filename (png or pdf).",
    )
    parser.add_argument(
        "--title",
        default="LO cross section vs mass",
        help="Plot title.",
    )
    args = parser.parse_args()

    os.environ.setdefault("MPLCONFIGDIR", f"/tmp/matplotlib-{os.getuid()}")

    import matplotlib.pyplot as plt

    masses, xsecs, errs = load_xsec_table()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7.4, 5.8))
    ax.errorbar(
        masses,
        xsecs,
        yerr=errs,
        fmt="o-",
        color="#1f77b4",
        ecolor="#1f77b4",
        elinewidth=1.2,
        capsize=3,
        linewidth=2.0,
        markersize=5,
        label="LO xsec",
    )
    ax.set_yscale("log")
    ax.set_xlabel("Mass [GeV]")
    ax.set_ylabel("LO cross section [pb]")
    ax.set_title(args.title)
    ax.grid(True, which="both", linestyle=":", linewidth=0.8, alpha=0.7)
    ax.set_xlim(min(masses) - 100, max(masses) + 100)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200)
    print(f"Saved plot to {out_path}")


if __name__ == "__main__":
    main()
