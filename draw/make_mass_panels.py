#!/usr/bin/env python3
import argparse
import os
from typing import List, Sequence, Tuple

from PIL import Image, ImageDraw


DEFAULT_PANELS: Sequence[Tuple[str, str, str]] = (
    ("figure71_mll_cr_2x2", "CR", "Mll"),
    ("figure72_mll_sr_2x2", "SR", "Mll"),
    ("figure73_mllg_cr_2x2", "CR", "Mllg"),
)


def parse_list(values: str) -> List[str]:
    return [value.strip() for value in values.split(",") if value.strip()]


def source_path(plot_dir: str, year: str, region: str, channel: str, variable: str) -> str:
    return os.path.join(plot_dir, region, f"{year}_{channel}", f"{variable}.png")


def open_grid_images(
    plot_dir: str,
    years: Sequence[str],
    channels: Sequence[str],
    region: str,
    variable: str,
    scale: float,
) -> Tuple[List[List[Image.Image]], List[str]]:
    rows: List[List[Image.Image]] = []
    missing: List[str] = []
    target_size = None

    for year in years:
        image_row: List[Image.Image] = []
        for channel in channels:
            path = source_path(plot_dir, year, region, channel, variable)
            if not os.path.exists(path):
                missing.append(path)
                continue
            image = Image.open(path).convert("RGB")
            if scale != 1.0:
                width = max(1, round(image.width * scale))
                height = max(1, round(image.height * scale))
                image = image.resize((width, height), Image.Resampling.LANCZOS)
            if target_size is None:
                target_size = image.size
            elif image.size != target_size:
                image = image.resize(target_size, Image.Resampling.LANCZOS)
            image_row.append(image)
        rows.append(image_row)

    return rows, missing


def make_panel(
    plot_dir: str,
    output_dir: str,
    years: Sequence[str],
    channels: Sequence[str],
    output_name: str,
    region: str,
    variable: str,
    scale: float,
    gap: int,
    title_height: int,
    overwrite: bool,
) -> str:
    rows, missing = open_grid_images(plot_dir, years, channels, region, variable, scale)
    if missing:
        missing_list = "\n  ".join(missing)
        raise FileNotFoundError(f"Missing input plot(s):\n  {missing_list}")
    if len(rows) != 2 or any(len(row) != 2 for row in rows):
        raise RuntimeError(f"Incomplete 2x2 panel inputs for {region} {variable}")

    cell_width, cell_height = rows[0][0].size
    canvas_width = 2 * cell_width + gap
    canvas_height = title_height + 2 * cell_height + gap
    canvas = Image.new("RGB", (canvas_width, canvas_height), "white")

    if title_height > 0:
        draw = ImageDraw.Draw(canvas)
        title = f"{variable} {region}: {years[0]}/{years[1]} x {channels[0]}/{channels[1]}"
        draw.text((max(10, gap), max(6, title_height // 4)), title, fill="black")

    for row_idx, row in enumerate(rows):
        for col_idx, image in enumerate(row):
            x = col_idx * (cell_width + gap)
            y = title_height + row_idx * (cell_height + gap)
            canvas.paste(image, (x, y))

    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, f"{output_name}.png")
    if os.path.exists(out_path) and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {out_path}")
    canvas.save(out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser(
        description="Build 2x2 mass panels for AN Figures 71-73."
    )
    parser.add_argument(
        "--plot-dir",
        default="plots",
        help="Directory containing per-variable plots from draw.py.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for panels. Defaults to <plot-dir>/panels.",
    )
    parser.add_argument(
        "--years",
        default="2017,2018",
        help="Comma-separated years. The first year is the top row.",
    )
    parser.add_argument(
        "--channels",
        default="Estar,Mustar",
        help="Comma-separated channels. The first channel is the left column.",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=1.0,
        help="Scale factor applied to each input plot before composing.",
    )
    parser.add_argument("--gap", type=int, default=10, help="Pixel gap between panels.")
    parser.add_argument(
        "--title-height",
        type=int,
        default=0,
        help="Optional title band height in pixels. Default is no extra title band.",
    )
    parser.add_argument(
        "--no-overwrite",
        action="store_true",
        help="Fail if an output panel already exists.",
    )
    args = parser.parse_args()

    years = parse_list(args.years)
    channels = parse_list(args.channels)
    if len(years) != 2:
        raise ValueError("--years must contain exactly two entries")
    if len(channels) != 2:
        raise ValueError("--channels must contain exactly two entries")
    if args.scale <= 0:
        raise ValueError("--scale must be positive")
    if args.gap < 0:
        raise ValueError("--gap must be non-negative")
    if args.title_height < 0:
        raise ValueError("--title-height must be non-negative")

    output_dir = args.output_dir or os.path.join(args.plot_dir, "panels")
    for output_name, region, variable in DEFAULT_PANELS:
        out_path = make_panel(
            args.plot_dir,
            output_dir,
            years,
            channels,
            output_name,
            region,
            variable,
            args.scale,
            args.gap,
            args.title_height,
            overwrite=not args.no_overwrite,
        )
        print(out_path)


if __name__ == "__main__":
    main()
