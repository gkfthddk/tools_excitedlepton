#!/usr/bin/env python3
"""Build parametric scale-shape and resolution-yield nuisance inputs."""

from __future__ import annotations

import argparse
import math
from pathlib import Path


DEFAULT_SIGNALFIT_DIR = Path(
    "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/SignalFit"
)
DEFAULT_RESOLUTION_YIELD_TABLE = (
    Path(__file__).resolve().parent / "resolution_yield_lnN_AN_table12.tsv"
)

CHANNELS = {
    "eeg": "Estar",
    "mmg": "Mustar",
}


def parse_fit_result(path: Path) -> dict[int, dict[str, float]]:
    rows: dict[int, dict[str, float]] = {}
    if not path.exists():
        return rows
    with path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 12:
                continue
            mass = int(float(parts[0]))
            rows[mass] = {
                "mean": float(parts[5]),
                "mean_err": float(parts[6]),
                "sigma": float(parts[7]),
                "sigma_err": float(parts[8]),
                "alpha": float(parts[9]),
                "gsigma": float(parts[11]),
            }
    return rows


def nominal_files(directory: Path, year: str, star: str) -> list[Path]:
    short_year = year[-2:]
    return [
        directory
        / f"AN_260710rangefix_finalmllg{short_year}{star}fitResult.txt",
        directory / f"230220mllg{short_year}{star}fitResult.txt",
    ]


def shifted_file(directory: Path, year: str, star: str, variation: str) -> Path:
    if variation.startswith("MUO"):
        return directory / f"230719mllg{variation}{year[-2:]}{star}fitResult.txt"
    return directory / f"230220mllg{variation}{year[-2:]}{star}fitResult.txt"


def first_rows(paths: list[Path]) -> tuple[dict[int, dict[str, float]], Path | None]:
    for path in paths:
        rows = parse_fit_result(path)
        if rows:
            return rows, path
    return {}, None


def rel_shift(row: dict[str, float], nominal: dict[str, float], key: str) -> float:
    denom = nominal[key]
    if denom == 0:
        return 0.0
    return (row[key] - denom) / denom


def parse_resolution_yields(path: Path) -> dict[tuple[str, str], dict[str, float]]:
    assignments: dict[tuple[str, str], dict[str, float]] = {}
    if not path.is_file():
        raise RuntimeError(f"Missing resolution-yield table: {path}")

    with path.open() as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if parts[0] == "channel":
                continue
            if len(parts) < 4:
                raise RuntimeError(
                    f"Malformed resolution-yield row at {path}:{line_number}"
                )
            channel, year = parts[0], parts[1]
            if channel not in CHANNELS or year not in ("2017", "2018"):
                raise RuntimeError(
                    f"Unsupported resolution-yield key at {path}:{line_number}: "
                    f"{channel} {year}"
                )
            values = {
                "egm_res_lnN": float(parts[2]),
                "muo_res_lnN": float(parts[3]),
            }
            if any(not math.isfinite(value) or value < 1.0 for value in values.values()):
                raise RuntimeError(
                    f"Invalid resolution lnN at {path}:{line_number}: {parts[2:4]}"
                )
            key = (channel, year)
            if key in assignments:
                raise RuntimeError(f"Duplicate resolution-yield key in {path}: {key}")
            assignments[key] = values

    required = {(channel, year) for channel in CHANNELS for year in ("2017", "2018")}
    missing = sorted(required - set(assignments))
    if missing:
        raise RuntimeError(f"Missing resolution-yield assignments in {path}: {missing}")
    return assignments


def source_rows(
    dirs: list[Path],
    year: str,
    star: str,
    up_var: str,
    down_var: str,
) -> tuple[dict[int, dict[str, float]], dict[int, dict[str, float]]]:
    up, _ = first_rows([shifted_file(directory, year, star, up_var) for directory in dirs])
    down, _ = first_rows([shifted_file(directory, year, star, down_var) for directory in dirs])
    return up, down


def build_rows(
    signalfit_dir: Path,
    nominal_dir: Path,
    resolution_yields: dict[tuple[str, str], dict[str, float]],
):
    signalfit_dirs = [signalfit_dir]

    for channel, star in CHANNELS.items():
        for year in ("2017", "2018"):
            nominal, _ = first_rows(nominal_files(nominal_dir, year, star))
            egm_su, egm_sd = source_rows(signalfit_dirs, year, star, "EGMsu", "EGMsd")
            if channel == "mmg":
                muo_su, muo_sd = source_rows(signalfit_dirs, year, star, "MUOsu", "MUOsd")
            else:
                muo_su, muo_sd = {}, {}

            resolution = resolution_yields[(channel, year)]

            for mass in sorted(nominal):
                nom = nominal[mass]
                status = []

                def signed(up_rows, down_rows, nominal_rows, key):
                    source_nom = nominal_rows.get(mass, nom)
                    up_row = up_rows.get(mass)
                    down_row = down_rows.get(mass)
                    if up_row is None or down_row is None:
                        status.append(f"missing_{key}")
                        return 0.0, 0.0
                    return rel_shift(up_row, source_nom, key), rel_shift(down_row, source_nom, key)

                egm_scale_up, egm_scale_down = signed(egm_su, egm_sd, nominal, "mean")
                if channel == "mmg":
                    muo_scale_up, muo_scale_down = signed(muo_su, muo_sd, nominal, "mean")
                else:
                    muo_scale_up = muo_scale_down = 0.0

                yield {
                    "channel": channel,
                    "year": year,
                    "mass": mass,
                    "egm_scale_up_rel": egm_scale_up,
                    "egm_scale_down_rel": egm_scale_down,
                    "muo_scale_up_rel": muo_scale_up,
                    "muo_scale_down_rel": muo_scale_down,
                    "egm_res_lnN": resolution["egm_res_lnN"],
                    "muo_res_lnN": resolution["muo_res_lnN"],
                    "status": ",".join(status) if status else "ok",
                }


def write_rows(rows, output: Path, resolution_yield_table: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w") as handle:
        handle.write("# Signal shape nuisance inputs.\n")
        handle.write(
            "# Scale columns are signed relative mean shifts for parametric shape nuisances.\n"
        )
        handle.write(
            "# Resolution columns are yield lnN assignments from the explicit input table.\n"
        )
        handle.write(f"# Resolution source: {resolution_yield_table}\n")
        handle.write(
            "channel year mass_GeV egm_scale_up_rel egm_scale_down_rel "
            "muo_scale_up_rel muo_scale_down_rel egm_res_lnN muo_res_lnN status\n"
        )
        for row in rows:
            handle.write(
                "{channel} {year} {mass:d} {egm_scale_up_rel:.8g} "
                "{egm_scale_down_rel:.8g} {muo_scale_up_rel:.8g} "
                "{muo_scale_down_rel:.8g} {egm_res_lnN:.8g} "
                "{muo_res_lnN:.8g} {status}\n".format(**row)
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--signalfit-dir", type=Path, default=DEFAULT_SIGNALFIT_DIR)
    parser.add_argument(
        "--nominal-dir",
        type=Path,
        help="Nominal fit-result directory (defaults to --signalfit-dir)",
    )
    parser.add_argument(
        "--resolution-yield-table",
        type=Path,
        default=DEFAULT_RESOLUTION_YIELD_TABLE,
        help="channel/year resolution yield lnN assignments",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("limit/signal_shape_systematics.tsv"),
    )
    args = parser.parse_args()

    resolution_yields = parse_resolution_yields(args.resolution_yield_table)
    rows = list(
        build_rows(
            args.signalfit_dir,
            args.nominal_dir or args.signalfit_dir,
            resolution_yields,
        )
    )
    write_rows(rows, args.output, args.resolution_yield_table)
    missing = sum(1 for row in rows if row["status"] != "ok")
    print(f"Wrote {len(rows)} rows to {args.output}")
    print(f"Rows with missing inputs: {missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
