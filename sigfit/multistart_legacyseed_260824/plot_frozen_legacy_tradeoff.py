#!/usr/bin/env python3
"""Plot the likelihood-versus-residual tradeoff from a direct comparison."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


CHANNELS = ("17Estar", "17Mustar", "18Estar", "18Mustar")
MARKERS = {
    "17Estar": "o",
    "17Mustar": "s",
    "18Estar": "^",
    "18Mustar": "D",
}
REGIONS = (
    ("Full range", "new_over_legacy_full_pull2"),
    ("Shoulder", "new_over_legacy_shoulder_pull2"),
    ("Far tail", "new_over_legacy_far_tail_pull2"),
)


def read_metrics(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    if len(rows) != 88:
        raise RuntimeError(f"{path}: expected 88 rows, found {len(rows)}")
    return rows


def make_aggregate_scorecard(rows: list[dict[str, str]], output: Path) -> None:
    regions = (
        ("Full fit range", "full"),
        ("Below mode", "low"),
        ("Peak-to-q84 shoulder", "shoulder"),
        ("Above mode total", "high_total"),
        ("Far tail above q84", "far_tail"),
    )
    ratios = []
    for _, region in regions:
        new_total = sum(float(row[f"new_{region}_mean_pull2"]) for row in rows)
        legacy_total = sum(
            float(row[f"legacy_{region}_mean_pull2"]) for row in rows
        )
        ratios.append(new_total / legacy_total)

    figure, axis = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    positions = np.arange(len(regions))
    colors = ["#4b9560" if ratio < 1.0 else "#c9475b" for ratio in ratios]
    axis.barh(positions, ratios, color=colors, height=0.62)
    axis.axvspan(0.0, 1.0, color="#dcebdc", alpha=0.45, zorder=0)
    axis.axvspan(1.0, 1.6, color="#f2dfdc", alpha=0.45, zorder=0)
    axis.axvline(1.0, color="#222222", linewidth=1.4)
    axis.set_yticks(positions, [label for label, _ in regions])
    axis.invert_yaxis()
    axis.set_xlim(0.55, 1.58)
    axis.set_xlabel(
        r"Aggregate residual ratio, "
        r"$\Sigma\langle pull^2\rangle_{new}/"
        r"\Sigma\langle pull^2\rangle_{legacy}$"
    )
    axis.grid(axis="x", alpha=0.22)
    for position, ratio in zip(positions, ratios):
        change = 100.0 * (ratio - 1.0)
        direction = "lower" if change < 0.0 else "higher"
        text_x = ratio + 0.025
        horizontal_alignment = "left"
        if ratio > 1.3:
            text_x = 1.55
            horizontal_alignment = "right"
        axis.text(
            text_x,
            position,
            f"{ratio:.2f}  ({abs(change):.1f}% {direction})",
            va="center",
            ha=horizontal_alignment,
            color="#222222",
            fontsize=11,
            fontweight="bold" if "shoulder" in regions[position][0].lower() else "normal",
        )

    nll_better = sum(float(row["legacy_minus_new_nll"]) > 0.0 for row in rows)
    total_delta_nll = sum(float(row["legacy_minus_new_nll"]) for row in rows)
    figure.suptitle(
        "Aggregate in-sample comparison: improvement is concentrated in the tails",
        fontsize=15,
    )
    axis.set_title(
        f"Weighted NLL lower at {nll_better}/{len(rows)} mass points "
        f"(total legacy-new NLL = {total_delta_nll:.1f})",
        fontsize=11,
        pad=10,
    )
    figure.savefig(output.with_suffix(".png"), dpi=180, bbox_inches="tight")
    figure.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(figure)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metrics", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    rows = read_metrics(args.metrics)
    output = args.output or args.metrics.parent / "likelihood_residual_tradeoff"

    fig = plt.figure(figsize=(14, 7.4), constrained_layout=True)
    grid = fig.add_gridspec(1, 2, width_ratios=(1.65, 1.0))
    scatter_axis = fig.add_subplot(grid[0, 0])
    heatmap_axis = fig.add_subplot(grid[0, 1])

    masses = np.asarray([float(row["mass_GeV"]) for row in rows])
    color_norm = plt.Normalize(float(masses.min()), float(masses.max()))
    color_map = plt.get_cmap("viridis")
    for channel in CHANNELS:
        selected = [row for row in rows if row["year_channel"] == channel]
        x_values = np.asarray(
            [
                1000.0
                * float(row["legacy_minus_new_nll"])
                / float(row["sum_weights"])
                for row in selected
            ]
        )
        y_values = np.asarray(
            [float(row["new_over_legacy_shoulder_pull2"]) for row in selected]
        )
        channel_masses = np.asarray([float(row["mass_GeV"]) for row in selected])
        scatter_axis.scatter(
            x_values,
            y_values,
            c=channel_masses,
            cmap=color_map,
            norm=color_norm,
            marker=MARKERS[channel],
            s=55,
            linewidths=0.65,
            edgecolors="white",
            label=channel,
            zorder=3,
        )

    scatter_axis.axhspan(0.0, 1.0, color="#dcebdc", alpha=0.55, zorder=0)
    scatter_axis.axhspan(1.0, 3.0, color="#f2dfdc", alpha=0.55, zorder=0)
    scatter_axis.axhline(1.0, color="#333333", linewidth=1.2)
    scatter_axis.axvline(0.0, color="#333333", linewidth=1.0)
    scatter_axis.set_xlim(left=-0.5)
    scatter_axis.set_ylim(0.3, 2.95)
    scatter_axis.set_xlabel(
        r"Global likelihood improvement, "
        r"$(\mathrm{NLL}_{legacy}-\mathrm{NLL}_{new})/\Sigma w\times1000$"
    )
    scatter_axis.set_ylabel(
        r"Shoulder residual ratio, "
        r"$\langle pull^2\rangle_{new}/\langle pull^2\rangle_{legacy}$"
    )
    scatter_axis.grid(alpha=0.22)
    scatter_axis.legend(loc="upper right", frameon=False, ncol=2)
    scatter_axis.text(
        0.02,
        0.03,
        "Both metrics improve",
        transform=scatter_axis.transAxes,
        fontsize=10,
        color="#315f3b",
    )
    scatter_axis.text(
        0.02,
        0.95,
        "Global likelihood improves; shoulder worsens",
        transform=scatter_axis.transAxes,
        va="top",
        fontsize=10,
        color="#8a403b",
    )
    color_bar = fig.colorbar(
        plt.cm.ScalarMappable(norm=color_norm, cmap=color_map),
        ax=scatter_axis,
        pad=0.02,
        fraction=0.05,
    )
    color_bar.set_label(r"$M^*$ [GeV]")

    row_groups = [(channel, [r for r in rows if r["year_channel"] == channel])
                  for channel in CHANNELS]
    row_groups.append(("All", rows))
    fractions = np.empty((len(row_groups), len(REGIONS)))
    counts: list[list[tuple[int, int]]] = []
    for row_index, (_, selected) in enumerate(row_groups):
        row_counts = []
        for column_index, (_, field) in enumerate(REGIONS):
            improved = sum(float(row[field]) < 1.0 for row in selected)
            total = len(selected)
            fractions[row_index, column_index] = 100.0 * improved / total
            row_counts.append((improved, total))
        counts.append(row_counts)

    image = heatmap_axis.imshow(
        fractions,
        cmap="RdYlGn",
        vmin=0.0,
        vmax=100.0,
        aspect="auto",
    )
    heatmap_axis.set_xticks(
        np.arange(len(REGIONS)), [region[0] for region in REGIONS]
    )
    heatmap_axis.set_yticks(
        np.arange(len(row_groups)), [group[0] for group in row_groups]
    )
    heatmap_axis.set_title("Mass points with lower residual mean pull-squared")
    heatmap_axis.tick_params(axis="x", rotation=25)
    heatmap_axis.axhline(3.5, color="white", linewidth=2.0)
    for row_index in range(fractions.shape[0]):
        for column_index in range(fractions.shape[1]):
            improved, total = counts[row_index][column_index]
            value = fractions[row_index, column_index]
            text_color = "white" if value < 25.0 or value > 78.0 else "black"
            heatmap_axis.text(
                column_index,
                row_index,
                f"{improved}/{total}\n{value:.0f}%",
                ha="center",
                va="center",
                color=text_color,
                fontsize=11,
                fontweight="bold" if row_index == len(row_groups) - 1 else "normal",
            )
    heatmap_color_bar = fig.colorbar(image, ax=heatmap_axis, pad=0.03, fraction=0.06)
    heatmap_color_bar.set_label("Improved mass points [%]")

    fig.suptitle(
        "New constrained signal fit vs frozen legacy: likelihood-residual tradeoff",
        fontsize=16,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output.with_suffix(".png"), dpi=180, bbox_inches="tight")
    fig.savefig(output.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)
    scorecard_output = output.parent / "aggregate_improvement_scorecard"
    make_aggregate_scorecard(rows, scorecard_output)
    print(f"wrote {output.with_suffix('.png')}")
    print(f"wrote {output.with_suffix('.pdf')}")
    print(f"wrote {scorecard_output.with_suffix('.png')}")
    print(f"wrote {scorecard_output.with_suffix('.pdf')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
