#!/usr/bin/env python3
"""Summarize the focused background-correlation expected-limit A/B test."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import uproot


CASES = {
    "sh-sh": ("shared", "shared"),
    "sh-di": ("shared", "decorrelated"),
    "di-sh": ("decorrelated", "shared"),
    "di-di": ("decorrelated", "decorrelated"),
}
CHANNELS = ("eeg", "mmg")
MASSES = (250, 500)
QUANTILES = (
    ("exp_m2s", 0.025),
    ("exp_m1s", 0.16),
    ("exp_median", 0.5),
    ("exp_p1s", 0.84),
    ("exp_p2s", 0.975),
)


def read_limits(path: Path) -> dict[str, float]:
    with uproot.open(path) as root_file:
        arrays = root_file["limit"].arrays(
            ["limit", "quantileExpected"], library="np"
        )
    limits = arrays["limit"]
    quantiles = arrays["quantileExpected"]
    result = {}
    for name, target in QUANTILES:
        matches = np.flatnonzero(
            np.isclose(quantiles, target, rtol=0, atol=5e-4)
        )
        if len(matches) != 1:
            raise RuntimeError(
                f"{path}: expected one {target} quantile, found {len(matches)}"
            )
        result[name] = float(limits[matches[0]])
    values = [result[name] for name, _ in QUANTILES]
    if not all(np.isfinite(values)) or values != sorted(values):
        raise RuntimeError(f"{path}: expected limits are not finite and ordered")
    return result


def make_plot(rows: list[dict[str, object]], output_prefix: Path) -> None:
    import matplotlib.pyplot as plt

    colors = {
        "sh-sh": "#4C78A8",
        "sh-di": "#F58518",
        "di-sh": "#54A24B",
        "di-di": "#B43E8F",
    }
    labels = {
        "sh-sh": "shared pars / shared index",
        "sh-di": "shared pars / decorrelated index",
        "di-sh": "decorrelated pars / shared index",
        "di-di": "decorrelated pars / decorrelated index",
    }
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.2), sharex="col")
    for column, channel in enumerate(CHANNELS):
        channel_rows = [row for row in rows if row["channel"] == channel]
        for case_name in CASES:
            selected = [
                row for row in channel_rows if row["case"] == case_name
            ]
            selected.sort(key=lambda row: int(row["mass_GeV"]))
            masses = [int(row["mass_GeV"]) for row in selected]
            medians = [float(row["exp_median_fb"]) for row in selected]
            ratios = [float(row["ratio_to_sh_sh"]) for row in selected]
            axes[0, column].plot(
                masses,
                medians,
                marker="o",
                color=colors[case_name],
                linewidth=1.8,
                label=labels[case_name],
            )
            axes[1, column].plot(
                masses,
                ratios,
                marker="o",
                color=colors[case_name],
                linewidth=1.8,
            )
        axes[0, column].set_title(channel)
        axes[0, column].set_ylabel("Expected median limit [fb]")
        axes[0, column].grid(axis="y", alpha=0.3)
        axes[1, column].axhline(1.0, color="#333333", linewidth=1.0)
        axes[1, column].set_ylabel("Ratio to sh-sh")
        axes[1, column].set_xlabel("Mass [GeV]")
        axes[1, column].set_xticks(MASSES)
        axes[1, column].grid(axis="y", alpha=0.3)
    axes[0, 1].legend(frameon=False, fontsize=9)
    fig.suptitle("Background correlation A/B: 2017+2018 expected limits")
    fig.tight_layout()
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_prefix.with_suffix(".png"), dpi=200)
    fig.savefig(output_prefix.with_suffix(".pdf"))
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_base = (
        Path(__file__).resolve().parent
        / "AN260710_limit_20260710"
        / "bkgcorr_ab"
    )
    parser.add_argument("--base-dir", type=Path, default=default_base)
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args()

    rows = []
    medians = {}
    for case_name, (parameter_mode, index_mode) in CASES.items():
        for channel in CHANNELS:
            for mass in MASSES:
                path = (
                    args.base_dir
                    / "outputs"
                    / case_name
                    / channel
                    / f"higgsCombineTest.AsymptoticLimits.{channel}{mass}.root"
                )
                if not path.is_file():
                    raise RuntimeError(f"Missing A/B output: {path}")
                values = read_limits(path)
                medians[(case_name, channel, mass)] = values["exp_median"]
                rows.append(
                    {
                        "case": case_name,
                        "continuous_parameters": parameter_mode,
                        "pdf_index": index_mode,
                        "channel": channel,
                        "mass_GeV": mass,
                        **{f"{name}_fb": value for name, value in values.items()},
                        "root_file": str(path.resolve()),
                    }
                )

    for row in rows:
        baseline = medians[("sh-sh", row["channel"], row["mass_GeV"])]
        row["ratio_to_sh_sh"] = float(row["exp_median_fb"]) / baseline

    summary_dir = args.base_dir / "summary"
    summary_dir.mkdir(parents=True, exist_ok=True)
    output_prefix = summary_dir / "bkgcorr_ab"
    with output_prefix.with_suffix(".csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    if not args.no_plot:
        make_plot(rows, output_prefix)
    print(f"Wrote {output_prefix.with_suffix('.csv')} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
