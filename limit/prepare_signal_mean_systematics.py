#!/usr/bin/env python3
"""Build signal-mean lnN inputs from nominal and shifted signal-fit results."""

from __future__ import annotations

import argparse
import math
from pathlib import Path


DEFAULT_SIGNALFIT_DIR = Path(
    "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/SignalFit"
)

CHANNELS = {
    "eeg": "Estar",
    "mmg": "Mustar",
}

SOURCES = {
    "egm_scale": ("EGMsu", "EGMsd"),
    "egm_resolution": ("EGMru", "EGMrd"),
    "muo_scale": ("MUOsu", "MUOsd"),
    "muo_resolution": ("MUOru", "MUOrd"),
}


def parse_fit_result(path: Path) -> dict[int, float]:
    rows: dict[int, float] = {}
    if not path.exists():
        return rows
    with path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 7:
                continue
            mass = int(float(parts[0]))
            mean = float(parts[5])
            rows[mass] = mean
    return rows


def shifted_file(signalfit_dir: Path, year: str, star: str, variation: str) -> Path:
    if variation.startswith("MUO"):
        return signalfit_dir / f"230719mllg{variation}{year[-2:]}{star}fitResult.txt"
    return signalfit_dir / f"230220mllg{variation}{year[-2:]}{star}fitResult.txt"


def parse_first_existing(paths: list[Path]) -> tuple[dict[int, float], Path | None]:
    for path in paths:
        rows = parse_fit_result(path)
        if rows:
            return rows, path
    return {}, None


def source_shift(
    signalfit_dirs: list[Path],
    year: str,
    star: str,
    mass: int,
    nominal_mean: float,
    source: str,
    variation_dirs: list[Path] | None = None,
) -> tuple[float, list[str], list[str]]:
    up_variation, down_variation = SOURCES[source]
    search_dirs = variation_dirs or signalfit_dirs
    shifts = []
    used = []
    missing = []
    for variation in (up_variation, down_variation):
        paths = [shifted_file(signalfit_dir, year, star, variation) for signalfit_dir in search_dirs]
        rows, path = parse_first_existing(paths)
        shifted_mean = rows.get(mass)
        if shifted_mean is None:
            missing.append(variation)
            continue
        shifts.append(abs(shifted_mean - nominal_mean) / nominal_mean)
        used.append(variation)
    return (max(shifts) if shifts else 0.0), used, missing


def nominal_mean_from_dirs(
    signalfit_dirs: list[Path],
    year: str,
    star: str,
    mass: int,
) -> tuple[float | None, Path | None]:
    rows, path = parse_first_existing(
        [
            signalfit_dir / f"230220mllg{year[-2:]}{star}fitResult.txt"
            for signalfit_dir in signalfit_dirs
        ]
    )
    return rows.get(mass), path


def build_rows(
    signalfit_dirs: list[Path],
    egm_resolution_dirs: list[Path] | None = None,
    egm_resolution_nominal_dirs: list[Path] | None = None,
    muo_resolution_dirs: list[Path] | None = None,
    muo_resolution_nominal_dirs: list[Path] | None = None,
):
    egm_resolution_dirs = egm_resolution_dirs or []
    egm_resolution_nominal_dirs = egm_resolution_nominal_dirs or []
    muo_resolution_dirs = muo_resolution_dirs or []
    muo_resolution_nominal_dirs = muo_resolution_nominal_dirs or []
    for channel, star in CHANNELS.items():
        for year in ("2017", "2018"):
            nominal, nominal_path = parse_first_existing(
                [
                    signalfit_dir / f"230220mllg{year[-2:]}{star}fitResult.txt"
                    for signalfit_dir in signalfit_dirs
                ]
            )
            for mass in sorted(nominal):
                nominal_mean = nominal[mass]
                components = {}
                used_sources: list[str] = []
                missing_sources: list[str] = []
                for source in SOURCES:
                    if source.startswith("muo_") and channel != "mmg":
                        components[source] = 0.0
                        continue
                    source_nominal_mean = nominal_mean
                    variation_dirs = None
                    if source == "egm_resolution":
                        variation_dirs = egm_resolution_dirs + signalfit_dirs if egm_resolution_dirs else None
                        if egm_resolution_nominal_dirs:
                            override_mean, override_path = nominal_mean_from_dirs(
                                egm_resolution_nominal_dirs, year, star, mass
                            )
                            if override_mean is not None:
                                source_nominal_mean = override_mean
                    if source == "muo_resolution":
                        variation_dirs = muo_resolution_dirs + signalfit_dirs if muo_resolution_dirs else None
                        if muo_resolution_nominal_dirs:
                            override_mean, override_path = nominal_mean_from_dirs(
                                muo_resolution_nominal_dirs, year, star, mass
                            )
                            if override_mean is not None:
                                source_nominal_mean = override_mean
                    value, used, missing = source_shift(
                        signalfit_dirs,
                        year,
                        star,
                        mass,
                        source_nominal_mean,
                        source,
                        variation_dirs,
                    )
                    components[source] = value
                    used_sources.extend(f"{source}:{item}" for item in used)
                    missing_sources.extend(f"{source}:{item}" for item in missing)
                total_rel = math.sqrt(sum(value * value for value in components.values()))
                yield {
                    "channel": channel,
                    "year": year,
                    "mass": mass,
                    "nominal_mean": nominal_mean,
                    **components,
                    "total_rel": total_rel,
                    "lnN": 1.0 + total_rel,
                    "used_sources": ",".join(used_sources) if used_sources else "-",
                    "missing_sources": ",".join(missing_sources) if missing_sources else "-",
                }


def write_table(
    rows,
    output: Path,
    signalfit_dirs: list[Path],
    egm_resolution_dirs: list[Path] | None = None,
    egm_resolution_nominal_dirs: list[Path] | None = None,
    muo_resolution_dirs: list[Path] | None = None,
    muo_resolution_nominal_dirs: list[Path] | None = None,
) -> None:
    egm_resolution_dirs = egm_resolution_dirs or []
    egm_resolution_nominal_dirs = egm_resolution_nominal_dirs or []
    muo_resolution_dirs = muo_resolution_dirs or []
    muo_resolution_nominal_dirs = muo_resolution_nominal_dirs or []
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w") as handle:
        handle.write(
            "# Signal mean-mass uncertainty from shifted signal-fit mean values.\n"
        )
        handle.write(
            "# Source directories: "
            + ", ".join(str(path) for path in signalfit_dirs)
            + "\n"
        )
        handle.write(
            "# total_rel is the quadrature sum of available component relative mean shifts; lnN = 1 + total_rel.\n"
        )
        if egm_resolution_dirs:
            handle.write(
                "# egm_resolution_rel uses shifted means from: "
                + ", ".join(str(path) for path in egm_resolution_dirs)
                + "\n"
            )
        if egm_resolution_nominal_dirs:
            handle.write(
                "# egm_resolution_rel uses nominal means from: "
                + ", ".join(str(path) for path in egm_resolution_nominal_dirs)
                + "\n"
            )
        if muo_resolution_dirs:
            handle.write(
                "# muo_resolution_rel uses shifted means from: "
                + ", ".join(str(path) for path in muo_resolution_dirs)
                + "\n"
            )
        if muo_resolution_nominal_dirs:
            handle.write(
                "# muo_resolution_rel uses nominal means from: "
                + ", ".join(str(path) for path in muo_resolution_nominal_dirs)
                + "\n"
            )
        handle.write(
            "# missing_sources lists unavailable variation files or missing mass rows and should be checked before final AN approval.\n"
        )
        handle.write(
            "channel year mass_GeV nominal_mean_GeV egm_scale_rel "
            "egm_resolution_rel muo_scale_rel muo_resolution_rel total_rel "
            "lnN used_sources missing_sources\n"
        )
        for row in rows:
            handle.write(
                "{channel} {year} {mass:d} {nominal_mean:.6g} "
                "{egm_scale:.6g} {egm_resolution:.6g} {muo_scale:.6g} "
                "{muo_resolution:.6g} {total_rel:.6g} {lnN:.6g} "
                "{used_sources} {missing_sources}\n".format(**row)
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--signalfit-dir",
        type=Path,
        default=DEFAULT_SIGNALFIT_DIR,
        help="Directory containing nominal and shifted *fitResult.txt files.",
    )
    parser.add_argument(
        "--extra-signalfit-dir",
        type=Path,
        action="append",
        default=[],
        help=(
            "Additional directory to search for shifted *fitResult.txt files. "
            "Useful for locally generated MUO resolution results."
        ),
    )
    parser.add_argument(
        "--egm-resolution-dir",
        type=Path,
        action="append",
        default=[],
        help=(
            "Directory containing EGMru/EGMrd fit results to prefer for "
            "egm_resolution shifts."
        ),
    )
    parser.add_argument(
        "--egm-resolution-nominal-dir",
        type=Path,
        action="append",
        default=[],
        help=(
            "Directory containing nominal fit results to use only as the "
            "reference for egm_resolution shifts."
        ),
    )
    parser.add_argument(
        "--muo-resolution-dir",
        type=Path,
        action="append",
        default=[],
        help=(
            "Directory containing MUOru/MUOrd fit results to prefer for "
            "muo_resolution shifts."
        ),
    )
    parser.add_argument(
        "--muo-resolution-nominal-dir",
        type=Path,
        action="append",
        default=[],
        help=(
            "Directory containing nominal Mustar fit results to use only as "
            "the reference for muo_resolution shifts."
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("limit/signal_mean_lnN.tsv"),
        help="Output TSV consumed by make_datacards_eeg_1718.sh.",
    )
    args = parser.parse_args()

    signalfit_dirs = [args.signalfit_dir] + args.extra_signalfit_dir
    rows = list(
        build_rows(
            signalfit_dirs,
            args.egm_resolution_dir,
            args.egm_resolution_nominal_dir,
            args.muo_resolution_dir,
            args.muo_resolution_nominal_dir,
        )
    )
    write_table(
        rows,
        args.output,
        signalfit_dirs,
        args.egm_resolution_dir,
        args.egm_resolution_nominal_dir,
        args.muo_resolution_dir,
        args.muo_resolution_nominal_dir,
    )

    missing_count = sum(1 for row in rows if row["missing_sources"] != "-")
    print(f"Wrote {len(rows)} rows to {args.output}")
    if missing_count:
        print(f"Rows with missing component variations: {missing_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
