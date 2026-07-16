#!/usr/bin/env python3
"""Cross-check signal-yield changes from EGM and muon resolution shifts.

The legacy shifted quantities are filled after the nominal event selection.  The
integrals computed here therefore measure migration through the stored Mllg
histogram range, not a full acceptance change from rerunning shifted selection.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_EGM_DIR = Path(
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
    "Analysis_SignalTree/output"
)
DEFAULT_MUO_DIR = Path(
    "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/"
    "Analysis_SignalTree_muonsyst/output"
)
DEFAULT_DETAIL = SCRIPT_DIR / "systematics_validation/resolution_yield_masspoints.tsv"
DEFAULT_SUMMARY = SCRIPT_DIR / "systematics_validation/resolution_yield_summary.tsv"
MASSES = list(range(250, 5001, 250)) + [5500, 6000]
CHANNELS = {"eeg": "Estar", "mmg": "Mustar"}
AN_ASSIGNMENTS = {
    ("eeg", "egm_resolution"): 0.010,
    # Table 12 reports these as <0.1%; 0.1% is the conservative card value.
    ("mmg", "egm_resolution"): 0.001,
    ("mmg", "muo_resolution"): 0.001,
}


def import_uproot():
    try:
        import uproot  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "uproot is required. Activate the llgm environment first:\n"
            '  eval "$(/u/user/yulee/.local/bin/micromamba shell hook -s bash)"\n'
            "  micromamba activate llgm"
        ) from exc
    return uproot


def signal_file(directory: Path, channel: str, year: int, mass: int) -> Path:
    star = CHANNELS[channel]
    official = directory / f"Official{year}UL{star}_m{mass}.root"
    if official.is_file():
        return official
    private = directory / f"Private{year}UL{star}_m{mass}.root"
    if private.is_file():
        return private
    raise RuntimeError(f"Missing resolution input: {official}")


def relative_shift(nominal: float, varied: float, source: Path) -> float:
    if not math.isfinite(nominal) or nominal == 0.0:
        raise RuntimeError(f"Invalid nominal yield {nominal} in {source}")
    return (varied - nominal) / nominal


def selected_tree_yield(arrays: dict[str, Any], branch: str) -> float:
    import numpy as np

    mass = arrays[branch]
    weights = arrays["Wsfl1"] * arrays["Wpu"]
    selected = np.isfinite(mass) & np.isfinite(weights) & (mass >= 0.0) & (mass < 20000.0)
    return float(weights[selected].sum())


def egm_rows(uproot: Any, directory: Path, masses: list[int]) -> list[dict[str, Any]]:
    rows = []
    branches = ["mllg", "mllgEGMru", "mllgEGMrd", "Wsfl1", "Wpu"]
    for channel in CHANNELS:
        for year in (2017, 2018):
            print(f"Reading EGM resolution: {channel} {year}", file=sys.stderr, flush=True)
            for mass in masses:
                source = signal_file(directory, channel, year, mass)
                with uproot.open(source) as root_file:
                    try:
                        arrays = root_file["SSBMiniTree"].arrays(branches, library="np")
                    except KeyError as exc:
                        raise RuntimeError(f"Missing EGM resolution branch in {source}") from exc
                nominal = selected_tree_yield(arrays, "mllg")
                for direction, branch in (("up", "mllgEGMru"), ("down", "mllgEGMrd")):
                    varied = selected_tree_yield(arrays, branch)
                    signed = relative_shift(nominal, varied, source)
                    rows.append(
                        {
                            "channel": channel,
                            "year": year,
                            "mass_GeV": mass,
                            "source": "egm_resolution",
                            "direction": direction,
                            "method": "postselection_tree_integral_0_20000",
                            "nominal_yield": nominal,
                            "varied_yield": varied,
                            "signed_relative_shift": signed,
                            "absolute_relative_shift": abs(signed),
                            "source_file": str(source),
                        }
                    )
    return rows


def histogram_yield(root_file: Any, name: str, source: Path) -> float:
    try:
        return float(root_file[name].values(flow=False).sum())
    except KeyError as exc:
        raise RuntimeError(f"Missing histogram {name} in {source}") from exc


def muo_rows(uproot: Any, directory: Path, masses: list[int]) -> list[dict[str, Any]]:
    rows = []
    for year in (2017, 2018):
        print(f"Reading muon resolution: mmg {year}", file=sys.stderr, flush=True)
        for mass in masses:
            source = signal_file(directory, "mmg", year, mass)
            with uproot.open(source) as root_file:
                nominal = histogram_yield(root_file, "h5_Mllg", source)
                for direction, histogram in (("up", "ru5_Mllg"), ("down", "rd5_Mllg")):
                    varied = histogram_yield(root_file, histogram, source)
                    signed = relative_shift(nominal, varied, source)
                    rows.append(
                        {
                            "channel": "mmg",
                            "year": year,
                            "mass_GeV": mass,
                            "source": "muo_resolution",
                            "direction": direction,
                            "method": "postselection_hist_integral_0_20000",
                            "nominal_yield": nominal,
                            "varied_yield": varied,
                            "signed_relative_shift": signed,
                            "absolute_relative_shift": abs(signed),
                            "source_file": str(source),
                        }
                    )
    return rows


def summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, int, str], list[dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault((row["channel"], row["year"], row["source"]), []).append(row)

    summary = []
    for (channel, year, source), candidates in sorted(groups.items()):
        largest = max(candidates, key=lambda row: row["absolute_relative_shift"])
        assigned = AN_ASSIGNMENTS[(channel, source)]
        summary.append(
            {
                "channel": channel,
                "year": year,
                "source": source,
                "computed_max_relative": largest["absolute_relative_shift"],
                "computed_lnN": 1.0 + largest["absolute_relative_shift"],
                "source_mass_GeV": largest["mass_GeV"],
                "source_direction": largest["direction"],
                "an_assigned_relative": assigned,
                "an_assigned_lnN": 1.0 + assigned,
                "comparison": (
                    "migration_only_below_assignment"
                    if largest["absolute_relative_shift"] <= assigned
                    else "migration_exceeds_assignment"
                ),
                "interpretation": "post-selection Mllg-range migration; not full acceptance",
            }
        )
    return summary


def write_tsv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(rows[0]),
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        for row in rows:
            output = {
                key: f"{value:.10g}" if isinstance(value, float) else value
                for key, value in row.items()
            }
            writer.writerow(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--egm-dir", type=Path, default=DEFAULT_EGM_DIR)
    parser.add_argument("--muo-dir", type=Path, default=DEFAULT_MUO_DIR)
    parser.add_argument("--mass", type=int, action="append", default=[])
    parser.add_argument("--detail-output", type=Path, default=DEFAULT_DETAIL)
    parser.add_argument("--summary-output", type=Path, default=DEFAULT_SUMMARY)
    args = parser.parse_args()

    masses = sorted(set(args.mass)) if args.mass else MASSES
    unsupported = sorted(set(masses) - set(MASSES))
    if unsupported:
        parser.error(f"unsupported mass points: {unsupported}")

    uproot = import_uproot()
    rows = egm_rows(uproot, args.egm_dir, masses)
    rows.extend(muo_rows(uproot, args.muo_dir, masses))
    summary = summarize(rows)
    write_tsv(args.detail_output, rows)
    write_tsv(args.summary_output, summary)

    print(f"Wrote {len(rows)} mass-point variations to {args.detail_output}")
    print(f"Wrote {len(summary)} summaries to {args.summary_output}")
    for row in summary:
        print(
            f"{row['channel']} {row['year']} {row['source']}: "
            f"computed={100.0 * row['computed_max_relative']:.6g}% "
            f"AN={100.0 * row['an_assigned_relative']:.6g}% "
            f"({row['comparison']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
