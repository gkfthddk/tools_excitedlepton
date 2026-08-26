#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
from collections import defaultdict


def _load_limits_with_uproot(path):
    import uproot  # type: ignore

    with uproot.open(path) as f:
        tree = f["limit"]
        limit = tree["limit"].array(library="np")
        quantile = tree["quantileExpected"].array(library="np")
    return list(zip(quantile.tolist(), limit.tolist()))


def load_limits(path):
    return _load_limits_with_uproot(path)


def parse_mass(filename):
    m = re.search(r"(?:eeg|mmg)(\d+)\.root$", filename)
    if not m:
        return None
    return int(m.group(1))


def collect_limit_records(input_dir, pattern, verbose=False):
    import glob

    files = sorted(glob.glob(os.path.join(input_dir, pattern)))
    records = {}
    for path in files:
        if verbose:
            print(f"Reading: {os.path.abspath(path)}")
        mass = parse_mass(os.path.basename(path))
        if mass is None:
            continue
        pairs = load_limits(path)
        if verbose:
            for q, v in pairs:
                print(f"  quantile={q} limit={v}")
        records[mass] = {
            "pairs": pairs,
            "path": os.path.abspath(path),
        }
    return records


def collect_limits(input_dir, pattern, verbose=False):
    return {
        mass: record["pairs"]
        for mass, record in collect_limit_records(input_dir, pattern, verbose).items()
    }


def merge_limit_records(primary, supplemental, cutoff_mass):
    """Use the primary source through cutoff and supplemental source above it."""
    if cutoff_mass <= 0:
        raise ValueError("supplemental cutoff mass must be positive")
    merged = {}
    sources = {}
    for mass, record in sorted(primary.items()):
        if mass <= cutoff_mass:
            merged[mass] = record
            sources[mass] = "primary"
    for mass, record in sorted(supplemental.items()):
        if mass > cutoff_mass:
            if mass in merged:
                raise ValueError(f"duplicate merged mass {mass}")
            merged[mass] = record
            sources[mass] = "supplemental"
    return merged, sources


def build_source_segments(masses, source_kinds, connect_sources=False):
    if not masses:
        return []
    if connect_sources:
        return [(0, len(masses))]
    segments = []
    start = 0
    for index in range(1, len(masses)):
        if source_kinds[masses[index]] != source_kinds[masses[index - 1]]:
            segments.append((start, index))
            start = index
    segments.append((start, len(masses)))
    return segments


def parse_required_masses(value):
    if not value:
        return []
    try:
        masses = [int(item.strip()) for item in value.split(",") if item.strip()]
    except ValueError as exc:
        raise ValueError("--required-masses must be a comma-separated integer list") from exc
    if not masses or any(mass <= 0 for mass in masses) or len(set(masses)) != len(masses):
        raise ValueError("--required-masses must contain unique positive integers")
    return masses


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def to_quantile_map(pairs):
    out = {}
    for q, v in pairs:
        out[float(q)] = float(v)
    return out


def get_quantile_value(qmap, target, tol=1e-3):
    for q, v in qmap.items():
        if abs(q - target) <= tol:
            return v
    return None


EXPECTED_QUANTILES = (0.025, 0.16, 0.5, 0.84, 0.975)


def validate_expected_pairs(pairs):
    qmap = to_quantile_map(pairs)
    values = [get_quantile_value(qmap, quantile) for quantile in EXPECTED_QUANTILES]
    missing = [
        quantile
        for quantile, value in zip(EXPECTED_QUANTILES, values)
        if value is None
    ]
    if missing:
        raise ValueError(f"missing expected quantiles {missing}")
    values = [float(value) for value in values]
    if not all(math.isfinite(value) for value in values):
        raise ValueError("expected limits are not all finite")
    if not all(left < right for left, right in zip(values, values[1:])):
        raise ValueError("expected limits are not strictly ordered")
    return values


def load_theory_table(path, y_column):
    groups = defaultdict(lambda: {"mass": [], "xsec": []})
    with open(path) as handle:
        header = None
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if header is None:
                header = parts
                required = {"curve", "mass_GeV", y_column}
                missing = sorted(required - set(header))
                if missing:
                    raise ValueError(
                        f"{path}:{line_number}: missing required column(s): {', '.join(missing)}"
                    )
                continue
            if len(parts) != len(header):
                raise ValueError(
                    f"{path}:{line_number}: expected {len(header)} columns, got {len(parts)}"
                )
            row = dict(zip(header, parts))
            curve = row["curve"]
            groups[curve]["mass"].append(float(row["mass_GeV"]))
            groups[curve]["xsec"].append(float(row[y_column]))
    if header is None:
        raise ValueError(f"{path}: no header found")
    return groups


def theory_curve_label(curve, lep_label=None):
    labels = {
        "Lambda10": r"Theory ($\Lambda=10$ TeV, NLO)",
        "Lambda15": r"Theory ($\Lambda=15$ TeV, NLO)",
        "Lambda25": r"Theory ($\Lambda=25$ TeV, NLO)",
    }
    if curve == "LambdaEqMass":
        lepton = lep_label or r"\ell^{\star}"
        return rf"Theory ($\Lambda=M_{{{lepton}}}$, NLO)"
    return labels.get(curve, f"Theory ({curve})")


# Theory curve provenance:
#
# These arrays are imported from the legacy
# /u/user/yulee/llgm/CMSSW_10_6_27/src/tools/draw_limits.py script.
# That script documents them only as curves from legacy DrawLimits_noObs macros.
# No standalone source table, generator card, PDF/k-factor recipe, or AN note
# reference is currently tracked in this repository.
#
# Units are fb, matching the plot y-axis. The "230621" set is the default
# because it was the default in the imported legacy workflow. Treat the exact
# PDF set, LO/NLO status, and k-factor application as unverified until the
# original DrawLimits_noObs macro or production note is recovered.
def theory_curves_nnpdf31_eeg():
    masses = [250, 500, 750, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
    xsecsml = [
        5.00e+06,
        1.89e+05,
        2.35e+04,
        4.69e+03,
        4.11e+02,
        5.75e+01,
        1.14e+01,
        2.82e+00,
        7.68e-01,
        2.35e-01,
        7.72e-02,
        2.72e-02,
    ]
    xsecs10 = [
        2.39e+01,
        1.37e+01,
        8.57e+00,
        5.68e+00,
        2.11e+00,
        8.48e-01,
        3.35e-01,
        1.39e-01,
        5.75e-02,
        2.43e-02,
        1.10e-02,
        4.72e-03,
    ]
    xsecs15 = [
        4.72e+00,
        2.75e+00,
        1.78e+00,
        1.11e+00,
        4.74e-01,
        2.12e-01,
        8.67e-02,
        3.71e-02,
        1.68e-02,
        7.83e-03,
        3.53e-03,
        1.58e-03,
    ]
    xsecs25 = [
        6.40e-01,
        3.66e-01,
        2.31e-01,
        1.51e-01,
        6.56e-02,
        2.91e-02,
        1.36e-02,
        6.40e-03,
        2.95e-03,
        1.43e-03,
        6.71e-04,
        3.04e-04,
    ]
    return masses, xsecsml, xsecs10, xsecs15, xsecs25


def theory_curves_nnpdf31_mmg():
    masses = [250, 500, 750, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
    xsecsml = [
        6.43e+06,
        2.43e+05,
        3.00e+04,
        5.96e+03,
        5.17e+02,
        7.22e+01,
        1.44e+01,
        3.59e+00,
        9.96e-01,
        3.12e-01,
        1.05e-01,
        3.78e-02,
    ]
    xsecs10 = [
        3.06e+01,
        1.76e+01,
        1.09e+01,
        7.22e+00,
        2.65e+00,
        1.06e+00,
        4.22e-01,
        1.77e-01,
        7.46e-02,
        3.22e-02,
        1.49e-02,
        6.55e-03,
    ]
    xsecs15 = [
        6.06e+00,
        3.52e+00,
        2.27e+00,
        1.41e+00,
        5.97e-01,
        2.66e-01,
        1.09e-01,
        4.73e-02,
        2.18e-02,
        1.04e-02,
        4.78e-03,
        2.19e-03,
    ]
    xsecs25 = [
        8.22e-01,
        4.70e-01,
        2.95e-01,
        1.92e-01,
        8.25e-02,
        3.65e-02,
        1.72e-02,
        8.16e-03,
        3.83e-03,
        1.89e-03,
        9.10e-04,
        4.22e-04,
    ]
    return masses, xsecsml, xsecs10, xsecs15, xsecs25


def theory_curves_nnpdf31(channel):
    if channel == "mmg":
        return theory_curves_nnpdf31_mmg()
    return theory_curves_nnpdf31_eeg()


def theory_curves_230621():
    masses_101525 = [250, 500, 750, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
    masses_add6 = [250, 500, 750, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 6000]
    xsecsml = [
        6.43e+06,
        2.43e+05,
        3.00e+04,
        5.96e+03,
        5.17e+02,
        7.22e+01,
        1.44e+01,
        3.59e+00,
        9.96e-01,
        3.12e-01,
        1.05e-01,
        3.78e-02,
        5.84e-03,
    ]
    xsecs10 = [
        3.06e+01,
        1.76e+01,
        1.09e+01,
        7.22e+00,
        2.65e+00,
        1.06e+00,
        4.22e-01,
        1.77e-01,
        7.46e-02,
        3.22e-02,
        1.49e-02,
        6.55e-03,
        1.273e-03,
    ]
    xsecs15 = [
        6.06e+00,
        3.52e+00,
        2.27e+00,
        1.41e+00,
        5.97e-01,
        2.66e-01,
        1.09e-01,
        4.73e-02,
        2.18e-02,
        1.04e-02,
        4.78e-03,
        2.19e-03,
    ]
    xsecs25 = [
        8.22e-01,
        4.70e-01,
        2.95e-01,
        1.92e-01,
        8.25e-02,
        3.65e-02,
        1.72e-02,
        8.16e-03,
        3.83e-03,
        1.89e-03,
        9.10e-04,
        4.22e-04,
    ]
    return masses_add6, masses_101525, xsecsml, xsecs10, xsecs15, xsecs25


def _y_tick_formatter(val, pos):
    if val <= 0:
        return ""
    exp = round(math.log10(val))
    if abs(val - 10**exp) / val > 1e-6:
        return ""
    if exp == 0:
        return "1"
    if exp == 1:
        return "10"
    return rf"$10^{{{exp}}}$"


from pathlib import Path
HOME = str(Path.home())
DEFAULT_INPUT_DIR_EEG = os.environ.get(
    "LLGM_LIMIT_INPUT_DIR_EEG",
    f"{HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/"
    "MyDataCards2/230621_limit_updates/Combine1718/230726_eeg_250_9000",
)
DEFAULT_INPUT_DIR_MMG = os.environ.get(
    "LLGM_LIMIT_INPUT_DIR_MMG",
    f"{HOME}/llgm/CMSSW_10_6_27/src/bokim_Combined/"
    "MyDataCards2/230621_limit_updates/Combine1718/230726_mmg_250_9000",
)


def main():
    parser = argparse.ArgumentParser(
        description="Draw expected limit bands directly from combine ROOT outputs."
    )
    parser.add_argument(
        "--input-dir",
        default=DEFAULT_INPUT_DIR_EEG,
        help="Directory with higgsCombineTest.AsymptoticLimits.*.root files.",
    )
    parser.add_argument(
        "--input-dir-eeg",
        default=DEFAULT_INPUT_DIR_EEG,
        help="Directory with eeg higgsCombineTest.AsymptoticLimits.eeg*.root files.",
    )
    parser.add_argument(
        "--input-dir-mmg",
        default=DEFAULT_INPUT_DIR_MMG,
        help="Directory with mmg higgsCombineTest.AsymptoticLimits.mmg*.root files.",
    )
    parser.add_argument(
        "--supplemental-input-dir-eeg",
        default=None,
        help="Optional eeg ROOT directory used only above --supplemental-above-mass.",
    )
    parser.add_argument(
        "--supplemental-input-dir-mmg",
        default=None,
        help="Optional mmg ROOT directory used only above --supplemental-above-mass.",
    )
    parser.add_argument(
        "--supplemental-above-mass",
        type=float,
        default=None,
        help=(
            "Use the primary input at or below this mass and the supplemental "
            "input above it; plot segments are not connected across the transition."
        ),
    )
    parser.add_argument(
        "--required-masses",
        default=None,
        help="Comma-separated masses that must have all five expected quantiles.",
    )
    parser.add_argument(
        "--primary-source-label",
        default="primary",
        help="Dataset/source label recorded for primary mass points.",
    )
    parser.add_argument(
        "--supplemental-source-label",
        default="supplemental",
        help="Dataset/source label recorded for supplemental mass points.",
    )
    parser.add_argument(
        "--source-transition-label",
        default=None,
        help="Optional annotation placed between the primary and supplemental segments.",
    )
    parser.add_argument(
        "--connect-source-segments",
        action="store_true",
        help=(
            "Connect bands and curves across a primary/supplemental dataset transition. "
            "The transition marker and provenance remain enabled."
        ),
    )
    parser.add_argument(
        "--provenance-output",
        default=None,
        help="Optional JSON recording each plotted mass, source ROOT file, and quantiles.",
    )
    parser.add_argument(
        "--limits-csv-output-dir",
        default=None,
        help="Optional directory for one mixed expected-limit CSV per channel.",
    )
    parser.add_argument(
        "--pattern",
        default=None,
        help="Optional filename pattern override. Defaults to the selected channel pattern.",
    )
    parser.add_argument(
        "--channels",
        default="eeg,mmg",
        help="Comma-separated channels to draw (eeg,mmg).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print full paths of ROOT files being read.",
    )
    parser.add_argument(
        "--output",
        default="limit_plot.png",
        help="Output plot filename (png or pdf).",
    )
    parser.add_argument("--dpi", type=int, default=300, help="Output DPI for raster images.")
    parser.add_argument(
        "--title",
        default="2017+2018 (13 TeV)",
        help="Label for lumi or dataset, shown on plot.",
    )
    parser.add_argument(
        "--include-observed",
        action="store_true",
        help="Also draw observed limits if available.",
    )
    parser.add_argument(
        "--include-theory",
        action="store_true",
        help=(
            "Draw theory curve(s). With --theory-table, read the table; otherwise "
            "draw hardcoded legacy DrawLimits_noObs curves."
        ),
    )
    parser.add_argument(
        "--theory-table",
        default=None,
        help=(
            "Optional whitespace TSV with columns curve mass_GeV sigma_LO_pb "
            "kfactor sigma_NLO_fb. Takes precedence over --theory-set."
        ),
    )
    parser.add_argument(
        "--theory-y-column",
        default="sigma_NLO_fb",
        help="Y-axis column to read from --theory-table.",
    )
    parser.add_argument(
        "--theory-set",
        choices=["nnpdf31", "230621"],
        default="230621",
        help="Which hardcoded legacy theory curves to draw when --theory-table is not set.",
    )
    parser.add_argument("--x-min", type=float, default=250.0, help="X-axis min.")
    parser.add_argument("--x-max", type=float, default=6000.0, help="X-axis max.")
    parser.add_argument(
        "--y-min",
        type=float,
        default=5e-3,
        help="Y-axis min. The default matches the AN Fig. 29 range.",
    )
    parser.add_argument(
        "--y-max",
        type=float,
        default=1e1,
        help="Y-axis max. The default matches the AN Fig. 29 range.",
    )
    parser.add_argument(
        "--lw-median", type=float, default=1.2, help="Line width for median expected."
    )
    parser.add_argument(
        "--lw-theory", type=float, default=1.2, help="Line width for theory curve."
    )
    parser.add_argument(
        "--lw-observed", type=float, default=1.8, help="Line width for observed curve."
    )
    parser.add_argument("--label-size", type=float, default=18, help="Axis label font size.")
    parser.add_argument("--tick-size", type=float, default=15, help="Tick label font size.")
    parser.add_argument("--cms-size", type=float, default=20, help="CMS label font size.")
    parser.add_argument(
        "--cms-extra-text",
        default="Simulation Preliminary",
        help="Extra CMS text, for example 'Work in progress'.",
    )
    parser.add_argument(
        "--prelim-size",
        type=float,
        default=14,
        help="Simulation Preliminary font size.",
    )
    parser.add_argument("--title-size", type=float, default=20, help="Title font size.")
    parser.add_argument("--legend-size", type=float, default=11, help="Legend font size.")
    parser.add_argument(
        "--legend-title-size", type=float, default=11, help="Legend title font size."
    )
    parser.add_argument(
        "--margin",
        type=float,
        default=0.06,
        help="Margin on all sides (fraction of figure).",
    )
    args = parser.parse_args()

    try:
        required_masses = parse_required_masses(args.required_masses)
    except ValueError as exc:
        parser.error(str(exc))
    supplemental_dirs = {
        "eeg": args.supplemental_input_dir_eeg,
        "mmg": args.supplemental_input_dir_mmg,
    }
    if any(supplemental_dirs.values()) and args.supplemental_above_mass is None:
        parser.error("supplemental inputs require --supplemental-above-mass")
    if args.supplemental_above_mass is not None and args.supplemental_above_mass <= 0:
        parser.error("--supplemental-above-mass must be positive")

    if "MPLCONFIGDIR" not in os.environ:
        os.environ["MPLCONFIGDIR"] = f"/tmp/matplotlib-{os.getuid()}"
        os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

    import matplotlib.pyplot as plt
    import mplhep as hep  # type: ignore

    provenance = {
        "mode": "primary_plus_supplemental" if args.supplemental_above_mass else "primary",
        "supplemental_above_mass_GeV": args.supplemental_above_mass,
        "connect_source_segments": args.connect_source_segments,
        "required_masses_GeV": required_masses,
        "channels": {},
    }

    def draw_channel(channel):
        lep_label = r"\mu^{\star}" if channel == "mmg" else r"e^{\star}"
        pattern = args.pattern or f"higgsCombineTest.AsymptoticLimits.{channel}*.root"
        if channel == "eeg":
            input_dir = args.input_dir_eeg
        elif channel == "mmg":
            input_dir = args.input_dir_mmg
        else:
            input_dir = args.input_dir
        primary_records = collect_limit_records(input_dir, pattern, verbose=args.verbose)
        supplemental_dir = supplemental_dirs.get(channel)
        if args.supplemental_above_mass is not None:
            if not supplemental_dir:
                raise ValueError(
                    f"{channel}: supplemental mode requires --supplemental-input-dir-{channel}"
                )
            supplemental_records = collect_limit_records(
                supplemental_dir, pattern, verbose=args.verbose
            )
            records, source_kinds = merge_limit_records(
                primary_records, supplemental_records, args.supplemental_above_mass
            )
        else:
            records = primary_records
            source_kinds = {mass: "primary" for mass in records}
        data = {mass: record["pairs"] for mass, record in records.items()}
        if not data:
            message = f"No combine ROOT files found for {channel}."
            if required_masses or args.supplemental_above_mass is not None:
                raise ValueError(message)
            print(message, file=sys.stderr)
            return

        masses = sorted(data.keys())
        expected_quantiles = list(EXPECTED_QUANTILES)
        arrays = {q: [] for q in expected_quantiles}
        observed = []
        filtered_masses = []
        for mass in masses:
            qmap = to_quantile_map(data[mass])
            try:
                expected_values = validate_expected_pairs(data[mass])
            except ValueError as exc:
                if required_masses or args.supplemental_above_mass is not None:
                    raise ValueError(f"{channel} mass {mass}: {exc}") from exc
                if args.verbose:
                    print(
                        f"Skipping {channel} mass {mass}: {exc}",
                        file=sys.stderr,
                    )
                continue
            filtered_masses.append(mass)
            for q, value in zip(expected_quantiles, expected_values):
                arrays[q].append(value)
            observed.append(get_quantile_value(qmap, -1.0))

        masses = filtered_masses
        if not masses:
            message = f"No complete limit points found for {channel}."
            if required_masses or args.supplemental_above_mass is not None:
                raise ValueError(message)
            print(message, file=sys.stderr)
            return
        missing_required = sorted(set(required_masses) - set(masses))
        if missing_required:
            raise ValueError(
                f"{channel}: required masses lack complete expected limits: "
                + ", ".join(map(str, missing_required))
            )

        expected_2p5 = arrays[0.025]
        expected_16 = arrays[0.16]
        expected_50 = arrays[0.5]
        expected_84 = arrays[0.84]
        expected_97p5 = arrays[0.975]

        points = []
        for index, mass in enumerate(masses):
            source_kind = source_kinds[mass]
            source_label = (
                args.primary_source_label
                if source_kind == "primary"
                else args.supplemental_source_label
            )
            root_path = records[mass]["path"]
            points.append(
                {
                    "mass_GeV": mass,
                    "source_kind": source_kind,
                    "source_label": source_label,
                    "root_file": root_path,
                    "root_sha256": file_sha256(root_path),
                    "expected": {
                        "minus2sigma": expected_2p5[index],
                        "minus1sigma": expected_16[index],
                        "median": expected_50[index],
                        "plus1sigma": expected_84[index],
                        "plus2sigma": expected_97p5[index],
                    },
                }
            )
        provenance["channels"][channel] = {"points": points}
        if args.limits_csv_output_dir:
            csv_dir = os.path.abspath(args.limits_csv_output_dir)
            os.makedirs(csv_dir, exist_ok=True)
            csv_path = os.path.join(csv_dir, f"expected_limits_mixed_lumi_{channel}.csv")
            with open(csv_path, "w", newline="") as handle:
                fieldnames = [
                    "mass",
                    "exp_m2s",
                    "exp_m1s",
                    "exp_median",
                    "exp_p1s",
                    "exp_p2s",
                    "source_kind",
                    "source_label",
                    "root_file",
                    "root_sha256",
                ]
                writer = csv.DictWriter(handle, fieldnames=fieldnames)
                writer.writeheader()
                for point in points:
                    expected = point["expected"]
                    writer.writerow(
                        {
                            "mass": point["mass_GeV"],
                            "exp_m2s": expected["minus2sigma"],
                            "exp_m1s": expected["minus1sigma"],
                            "exp_median": expected["median"],
                            "exp_p1s": expected["plus1sigma"],
                            "exp_p2s": expected["plus2sigma"],
                            "source_kind": point["source_kind"],
                            "source_label": point["source_label"],
                            "root_file": point["root_file"],
                            "root_sha256": point["root_sha256"],
                        }
                    )
            provenance["channels"][channel]["limits_csv"] = csv_path

        plt.style.use(hep.style.CMS)
        fig, ax = plt.subplots(figsize=(7.6, 6.4))
        ax.set_yscale("log")

        segments = build_source_segments(
            masses, source_kinds, connect_sources=args.connect_source_segments
        )

        band95 = band68 = median_line = None
        for segment_index, (lo, hi) in enumerate(segments):
            segment_masses = masses[lo:hi]
            current95 = ax.fill_between(
                segment_masses,
                expected_2p5[lo:hi],
                expected_97p5[lo:hi],
                color="#f3c623",
                label="95% expected" if segment_index == 0 else None,
                linewidth=0,
            )
            current68 = ax.fill_between(
                segment_masses,
                expected_16[lo:hi],
                expected_84[lo:hi],
                color="#63c132",
                label="68% expected" if segment_index == 0 else None,
                linewidth=0,
            )
            current_median, = ax.plot(
                segment_masses,
                expected_50[lo:hi],
                "k--",
                label="Median expected" if segment_index == 0 else None,
                linewidth=args.lw_median,
            )
            if segment_index == 0:
                band95, band68, median_line = current95, current68, current_median

        if args.supplemental_above_mass is not None:
            primary_masses = [mass for mass in masses if source_kinds[mass] == "primary"]
            supplemental_masses = [
                mass for mass in masses if source_kinds[mass] == "supplemental"
            ]
            if primary_masses and supplemental_masses:
                transition_x = 0.5 * (max(primary_masses) + min(supplemental_masses))
                ax.axvline(transition_x, color="0.45", linestyle=":", linewidth=0.9)
                if args.source_transition_label:
                    ax.text(
                        transition_x,
                        0.04,
                        args.source_transition_label,
                        transform=ax.get_xaxis_transform(),
                        rotation=90,
                        va="bottom",
                        ha="right",
                        fontsize=max(args.legend_size - 1, 7),
                        color="0.35",
                    )

        if args.include_observed and all(v is not None for v in observed):
            for lo, hi in segments:
                ax.plot(
                    masses[lo:hi],
                    observed[lo:hi],
                    "ko-",
                    label="Observed" if lo == 0 else None,
                    linewidth=args.lw_observed,
                    markersize=3,
                )

        theory_lines = []
        theory_labels = []
        if args.include_theory:
            if args.theory_table:
                theory_groups = load_theory_table(args.theory_table, args.theory_y_column)
                legacy_colors = {
                    "LambdaEqMass": "#7f7f7f",
                    "Lambda10": "red",
                    "Lambda15": "magenta",
                    "Lambda25": "blue",
                }
                fallback_colors = ["#17becf", "#9467bd", "#8c564b", "#e377c2"]
                for idx, (curve, values) in enumerate(theory_groups.items()):
                    label = theory_curve_label(curve, lep_label)
                    theory_lines.append(
                        ax.plot(
                            values["mass"],
                            values["xsec"],
                            color=legacy_colors.get(
                                curve, fallback_colors[idx % len(fallback_colors)]
                            ),
                            linestyle="-.",
                            linewidth=args.lw_theory,
                            label=label,
                        )[0]
                    )
                    theory_labels.append(label)
            elif args.theory_set == "230621":
                tadd6, t101525, xsecsml, xsecs10, xsecs15, xsecs25 = theory_curves_230621()
                theory_lines.append(
                    ax.plot(
                        tadd6,
                        xsecsml,
                        color="#7f7f7f",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=rf"Theory ($\Lambda=\it{{M}}_{{{lep_label}}}$)",
                    )[0]
                )
                theory_labels.append(rf"Theory ($\Lambda=\it{{M}}_{{{lep_label}}}$)")
                theory_lines.append(
                    ax.plot(
                        tadd6,
                        xsecs10,
                        color="red",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=10$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=10$ TeV)")
                theory_lines.append(
                    ax.plot(
                        t101525,
                        xsecs15,
                        color="magenta",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=15$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=15$ TeV)")
                theory_lines.append(
                    ax.plot(
                        t101525,
                        xsecs25,
                        color="blue",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=25$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=25$ TeV)")
            else:
                tmass, xsecsml, xsecs10, xsecs15, xsecs25 = theory_curves_nnpdf31(
                    channel
                )
                theory_lines.append(
                    ax.plot(
                        tmass,
                        xsecsml,
                        color="#7f7f7f",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=rf"Theory ($\Lambda=\it{{M}}_{{{lep_label}}}$)",
                    )[0]
                )
                theory_labels.append(rf"Theory ($\Lambda=\it{{M}}_{{{lep_label}}}$)")
                theory_lines.append(
                    ax.plot(
                        tmass,
                        xsecs10,
                        color="red",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=10$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=10$ TeV)")
                theory_lines.append(
                    ax.plot(
                        tmass,
                        xsecs15,
                        color="magenta",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=15$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=15$ TeV)")
                theory_lines.append(
                    ax.plot(
                        tmass,
                        xsecs25,
                        color="blue",
                        linestyle="-.",
                        linewidth=args.lw_theory,
                        label=r"Theory ($\Lambda=25$ TeV)",
                    )[0]
                )
                theory_labels.append(r"Theory ($\Lambda=25$ TeV)")

        if channel == "mmg":
            xlabel = r"$\it{M}_{\mu^{\star}}$ (GeV)"
            ylabel = r"$\sigma \cdot \it{B}(\mu^{\star}\to \mu\gamma)$ (fb)"
        else:
            xlabel = r"$\it{M}_{e^{\star}}$ (GeV)"
            ylabel = r"$\sigma \cdot \it{B}(e^{\star}\to e\gamma)$ (fb)"
        ax.set_xlabel(xlabel, fontsize=args.label_size)
        ax.set_ylabel(ylabel, fontsize=args.label_size)
        ax.set_xlim(args.x_min, args.x_max)
        ax.set_ylim(args.y_min, args.y_max)
        ax.grid(False)
        ax.tick_params(
            axis="both",
            which="both",
            direction="in",
            top=True,
            right=True,
            labelsize=args.tick_size,
        )
        for spine in ax.spines.values():
            spine.set_linewidth(0.9)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(_y_tick_formatter))

        ax.text(
            0.02,
            0.92,
            "CMS",
            transform=ax.transAxes,
            fontsize=args.cms_size,
            fontweight="bold",
        )
        ax.text(
            0.02,
            0.86,
            args.cms_extra_text,
            transform=ax.transAxes,
            fontsize=args.prelim_size,
            style="italic",
        )
        ax.text(
            1.0,
            1.02,
            args.title,
            transform=ax.transAxes,
            fontsize=args.title_size,
            ha="right",
        )

        handles = [median_line, band68, band95]
        labels = ["Median expected", "68% expected", "95% expected"]
        if theory_lines:
            handles.extend(theory_lines)
            labels.extend(theory_labels)
        ax.legend(
            handles,
            labels,
            title="95% CL upper limits",
            loc="upper right",
            bbox_to_anchor=(0.98, 0.98),
            frameon=False,
            fontsize=args.legend_size,
            title_fontsize=args.legend_title_size,
        )
        fig.subplots_adjust(
            left=args.margin,
            right=1.0 - args.margin,
            bottom=args.margin,
            top=1.0 - args.margin,
        )
        out_path = args.output
        if len(channels) > 1:
            stem, ext = os.path.splitext(args.output)
            out_path = f"{stem}_{channel}{ext}"
        output_parent = os.path.dirname(os.path.abspath(out_path))
        os.makedirs(output_parent, exist_ok=True)
        fig.savefig(out_path, dpi=args.dpi, bbox_inches="tight", pad_inches=0.02)
        provenance["channels"][channel]["plot"] = os.path.abspath(out_path)
        plt.close(fig)

    channels = [c.strip() for c in args.channels.split(",") if c.strip()]
    for channel in channels:
        draw_channel(channel)
    if args.provenance_output:
        provenance_path = os.path.abspath(args.provenance_output)
        os.makedirs(os.path.dirname(provenance_path), exist_ok=True)
        with open(provenance_path, "w") as handle:
            json.dump(provenance, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(f"Wrote provenance: {provenance_path}")


if __name__ == "__main__":
    main()
