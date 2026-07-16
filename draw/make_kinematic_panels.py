#!/usr/bin/env python3
import argparse
import os
from typing import Iterable, List, Sequence, Tuple

from PIL import Image, ImageDraw


KINEMATIC_GRID: Sequence[Sequence[str]] = (
    ("LePt1", "LePt2", "PhPt1"),
    ("LeEta1", "LeEta2", "PhEta1"),
    ("LePhi1", "LePhi2", "PhPhi1"),
)


def parse_list(values: str) -> List[str]:
    return [value.strip() for value in values.split(",") if value.strip()]


def iter_jobs(years: Iterable[str], regions: Iterable[str], channels: Iterable[str]):
    for year in years:
        for region in regions:
            for channel in channels:
                yield year, region, channel


def image_path(plot_dir: str, year: str, region: str, channel: str, variable: str) -> str:
    return os.path.join(plot_dir, region, f"{year}_{channel}", f"{variable}.png")


def open_panel_images(
    plot_dir: str,
    year: str,
    region: str,
    channel: str,
    scale: float,
) -> Tuple[List[List[Image.Image]], List[str]]:
    rows: List[List[Image.Image]] = []
    missing: List[str] = []
    target_size = None

    for row in KINEMATIC_GRID:
        image_row: List[Image.Image] = []
        for variable in row:
            path = image_path(plot_dir, year, region, channel, variable)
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
    year: str,
    region: str,
    channel: str,
    scale: float,
    gap: int,
    title_height: int,
    overwrite: bool,
) -> str:
    rows, missing = open_panel_images(plot_dir, year, region, channel, scale)
    if missing:
        missing_list = "\n  ".join(missing)
        raise FileNotFoundError(f"Missing input plot(s):\n  {missing_list}")
    if any(len(row) != 3 for row in rows):
        raise RuntimeError(f"Incomplete panel inputs for {year} {region} {channel}")

    cell_width, cell_height = rows[0][0].size
    canvas_width = 3 * cell_width + 2 * gap
    canvas_height = title_height + 3 * cell_height + 2 * gap
    canvas = Image.new("RGB", (canvas_width, canvas_height), "white")

    if title_height > 0:
        draw = ImageDraw.Draw(canvas)
        title = f"{year} {channel} {region} kinematics"
        draw.text((max(10, gap), max(6, title_height // 4)), title, fill="black")

    for row_idx, row in enumerate(rows):
        for col_idx, image in enumerate(row):
            x = col_idx * (cell_width + gap)
            y = title_height + row_idx * (cell_height + gap)
            canvas.paste(image, (x, y))

    out_dir = os.path.join(output_dir, region, f"{year}_{channel}")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "kinematics_3x3.png")
    if os.path.exists(out_path) and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {out_path}")
    canvas.save(out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser(
        description="Build 3x3 kinematic panel plots for AN Figures 63-70."
    )
    parser.add_argument(
        "--plot-dir",
        default="plots",
        help="Directory containing per-variable plots from draw.py.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory for panels. Defaults to --plot-dir.",
    )
    parser.add_argument("--years", default="2017,2018", help="Comma-separated years.")
    parser.add_argument("--regions", default="CR,SR", help="Comma-separated regions.")
    parser.add_argument("--channels", default="Estar,Mustar", help="Comma-separated channels.")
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

    if args.scale <= 0:
        raise ValueError("--scale must be positive")
    if args.gap < 0:
        raise ValueError("--gap must be non-negative")
    if args.title_height < 0:
        raise ValueError("--title-height must be non-negative")

    output_dir = args.output_dir or args.plot_dir
    years = parse_list(args.years)
    regions = parse_list(args.regions)
    channels = parse_list(args.channels)

    for year, region, channel in iter_jobs(years, regions, channels):
        out_path = make_panel(
            args.plot_dir,
            output_dir,
            year,
            region,
            channel,
            args.scale,
            args.gap,
            args.title_height,
            overwrite=not args.no_overwrite,
        )
        print(out_path)


if __name__ == "__main__":
    main()
