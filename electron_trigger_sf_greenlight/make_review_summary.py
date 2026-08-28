#!/usr/bin/env python3
"""Compose the four validated full-CR panels into two review figures."""

import argparse
import json
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt


FIGURES = {
    "01_event_sf_2017_2018": (
        "2017_event_electron_trigger_sf.png",
        "2018_event_electron_trigger_sf.png",
    ),
    "02_leading_electron_pt_2017_2018": (
        "2017_CR_LePt1_electron_trigger_sf_comparison.png",
        "2018_CR_LePt1_electron_trigger_sf_comparison.png",
    ),
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input-dir",
        default="outputs/cr_full",
        help="Directory containing the validated full-CR PNG files",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs/review_summary",
        help="Directory for the two composed review figures",
    )
    return parser.parse_args()


def compose(source_paths, output_stem, annotations):
    images = [mpimg.imread(path) for path in source_paths]
    heights = [image.shape[0] for image in images]
    widths = [image.shape[1] for image in images]
    figure_width = 16.0
    figure_height = figure_width * max(heights) / sum(widths)

    fig, axes = plt.subplots(1, 2, figsize=(figure_width, figure_height))
    for ax, image, annotation in zip(axes, images, annotations):
        ax.imshow(image)
        ax.set_axis_off()
        if annotation:
            ax.text(
                0.58,
                0.62,
                annotation,
                transform=ax.transAxes,
                fontsize=15,
                va="center",
                ha="left",
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9},
            )
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1, wspace=0.01)
    fig.savefig(output_stem.with_suffix(".png"), dpi=180, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = input_dir / "summary.json"
    if not report_path.is_file():
        raise FileNotFoundError("Missing validated input: {}".format(report_path))
    report = json.loads(report_path.read_text())
    if report.get("scope") != "full_CR":
        raise RuntimeError("Review summaries require the full_CR production")

    comparison_annotations = []
    for year in ("2017", "2018"):
        metrics = report["years"][year]["metrics"]["LePt1"]
        shift = 100.0 * (
            metrics["mc_with_etrig"] / metrics["mc_no_etrig"] - 1.0
        )
        comparison_annotations.append(
            "Integrated Data/MC\n"
            "SF off: {:.3f}\n"
            "SF on:  {:.3f}\n"
            "MC shift: {:+.2f}%".format(
                metrics["data_over_mc_no_etrig"],
                metrics["data_over_mc_with_etrig"],
                shift,
            )
        )

    annotations = {
        "01_event_sf_2017_2018": (
            r"$SF=\epsilon_{data}/\epsilon_{MC}$",
            r"$SF=\epsilon_{data}/\epsilon_{MC}$",
        ),
        "02_leading_electron_pt_2017_2018": tuple(comparison_annotations),
    }

    for output_name, filenames in FIGURES.items():
        source_paths = [input_dir / filename for filename in filenames]
        missing = [str(path) for path in source_paths if not path.is_file()]
        if missing:
            raise FileNotFoundError("Missing validated input: {}".format(", ".join(missing)))
        compose(source_paths, output_dir / output_name, annotations[output_name])

    print("Wrote two review figures to {}".format(output_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
