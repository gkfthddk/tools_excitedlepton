#!/usr/bin/env python3
"""Summarize inclusive and clean bias-study closure from FitDiagnostics files."""

from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


CANONICAL_MODELS = ("Atlas", "Dijet", "Envelope", "VV")


@dataclass(frozen=True)
class InputSpec:
    truth: str
    tag: str
    directory: Path


def good_status(status: int) -> bool:
    """Return whether Combine's encoded minimizer status is acceptable."""
    return status >= 0 and status % 100 == 0


def median(values: Sequence[float]) -> float:
    return float(statistics.median(values)) if values else math.nan


def parse_input(value: str) -> InputSpec:
    parts = value.split(":", 2)
    if len(parts) != 3 or not all(parts):
        raise argparse.ArgumentTypeError("input must be TRUTH:TAG:SETUP_DIR")
    return InputSpec(parts[0], parts[1], Path(parts[2]))


def canonical_files(spec: InputSpec) -> list[tuple[Path, int, int, str]]:
    model_pattern = "|".join(CANONICAL_MODELS)
    pattern = re.compile(
        rf"^fitDiagnostics{re.escape(spec.tag)}([012])sM(\d+)({model_pattern})\.root$"
    )
    fitdiag_dir = spec.directory / "fitdiag"
    found = []
    for path in fitdiag_dir.glob("fitDiagnostics*.root"):
        match = pattern.match(path.name)
        if match:
            found.append((path, int(match.group(1)), int(match.group(2)), match.group(3)))
    return sorted(found, key=lambda item: (item[1], item[2], item[3]))


def format_status_counts(counts: Counter[int]) -> str:
    return ";".join(f"{status}:{counts[status]}" for status in sorted(counts))


def summarize_file(root_module, path: Path, truth: str, injection: int, mass: int, model: str):
    source = root_module.TFile.Open(str(path))
    if not source or source.IsZombie():
        raise RuntimeError(f"cannot open {path}")
    tree = source.Get("tree_fit_sb")
    required = ("r", "rErr", "rLoErr", "rHiErr", "fit_status")
    if not tree or any(not tree.GetBranch(branch) for branch in required):
        source.Close()
        raise RuntimeError(f"missing tree_fit_sb branches in {path}")

    all_r: list[float] = []
    inclusive_pulls: list[float] = []
    clean_r: list[float] = []
    clean_pulls: list[float] = []
    status_counts: Counter[int] = Counter()
    invalid_rows = []

    for entry, row in enumerate(tree):
        r = float(row.r)
        r_err = float(row.rErr)
        r_lo = float(row.rLoErr)
        r_hi = float(row.rHiErr)
        status = int(row.fit_status)
        denom = 0.5 * (abs(r_lo) + abs(r_hi))
        finite_r = math.isfinite(r)
        valid_error = math.isfinite(denom) and denom > 0.0
        status_counts[status] += 1

        if finite_r:
            all_r.append(r)
        if finite_r and valid_error:
            inclusive_pulls.append((r - injection) / denom)
        if finite_r and valid_error and good_status(status):
            clean_r.append(r)
            clean_pulls.append((r - injection) / denom)
        if not valid_error:
            invalid_rows.append(
                {
                    "truth": truth,
                    "injection": f"{injection}s",
                    "mass": mass,
                    "model": model,
                    "entry": entry,
                    "r": r,
                    "rErr": r_err,
                    "rLoErr": r_lo,
                    "rHiErr": r_hi,
                    "fit_status": status,
                    "source_file": str(path),
                }
            )

    source.Close()
    nentries = sum(status_counts.values())
    bad_count = sum(count for status, count in status_counts.items() if not good_status(status))
    summary = {
        "truth": truth,
        "injection": f"{injection}s",
        "injected_r": injection,
        "mass": mass,
        "model": model,
        "fit_type": "envelope" if model == "Envelope" else "fixed",
        "nentries": nentries,
        "good_status_count": nentries - bad_count,
        "bad_status_count": bad_count,
        "bad_status_fraction": bad_count / nentries if nentries else math.nan,
        "valid_error_count": len(inclusive_pulls),
        "invalid_error_count": nentries - len(inclusive_pulls),
        "clean_count": len(clean_pulls),
        "median_r_inclusive": median(all_r),
        "median_pull_inclusive": median(inclusive_pulls),
        "median_r_clean": median(clean_r),
        "median_pull_clean": median(clean_pulls),
        "status_counts": format_status_counts(status_counts),
        "source_file": str(path),
    }
    status_rows = [
        {
            "truth": truth,
            "injection": f"{injection}s",
            "mass": mass,
            "model": model,
            "fit_type": summary["fit_type"],
            "fit_status": status,
            "count": count,
            "source_file": str(path),
        }
        for status, count in sorted(status_counts.items())
    ]
    return summary, status_rows, invalid_rows


def write_csv(path: Path, rows: Sequence[dict], fields: Sequence[str]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def aggregate_status(rows: Sequence[dict]) -> list[dict]:
    groups = defaultdict(lambda: {"files": 0, "entries": 0, "bad": 0, "invalid": 0})
    for row in rows:
        key = (row["truth"], row["fit_type"])
        group = groups[key]
        group["files"] += 1
        group["entries"] += row["nentries"]
        group["bad"] += row["bad_status_count"]
        group["invalid"] += row["invalid_error_count"]
    result = []
    for (truth, fit_type), values in sorted(groups.items()):
        entries = values["entries"]
        result.append(
            {
                "truth": truth,
                "fit_type": fit_type,
                "file_count": values["files"],
                "nentries": entries,
                "bad_status_count": values["bad"],
                "bad_status_fraction": values["bad"] / entries if entries else math.nan,
                "invalid_error_count": values["invalid"],
            }
        )
    return result


def max_pull_row(rows: Iterable[dict], field: str) -> dict:
    usable = [row for row in rows if row["fit_type"] == "fixed" and math.isfinite(row[field])]
    return max(usable, key=lambda row: abs(row[field]))


def figure_legend(figure, axes) -> None:
    handles_by_label = {}
    for axis_row in axes:
        for axis in axis_row:
            handles, labels = axis.get_legend_handles_labels()
            handles_by_label.update(zip(labels, handles))
    labels = sorted(handles_by_label)
    figure.legend(
        [handles_by_label[label] for label in labels],
        labels,
        loc="upper center",
        ncol=max(1, len(labels)),
        frameon=False,
    )


def make_plots(rows: Sequence[dict], output_dir: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    truths = [truth for truth in ("dijet", "vv", "atlas") if any(r["truth"] == truth for r in rows)]
    colors = {"Atlas": "#0072B2", "Dijet": "#009E73", "Envelope": "#555555", "VV": "#D55E00"}

    fig, axes = plt.subplots(len(truths), 3, figsize=(13.5, 3.25 * len(truths)), sharex=True, sharey=True)
    if len(truths) == 1:
        axes = [axes]
    for row_index, truth in enumerate(truths):
        for injection in range(3):
            axis = axes[row_index][injection]
            selected = [
                row for row in rows
                if row["truth"] == truth and row["injected_r"] == injection and row["fit_type"] == "fixed"
            ]
            for model in sorted({row["model"] for row in selected}):
                model_rows = sorted((row for row in selected if row["model"] == model), key=lambda row: row["mass"])
                masses = [row["mass"] for row in model_rows]
                axis.plot(masses, [row["median_pull_inclusive"] for row in model_rows], "o-", ms=3,
                          color=colors[model], label=f"{model} inclusive")
                axis.plot(masses, [row["median_pull_clean"] for row in model_rows], "--", lw=1.6,
                          color=colors[model], label=f"{model} clean")
            axis.axhline(0.0, color="black", lw=0.8)
            axis.axhline(0.5, color="#777777", lw=0.8, ls=":")
            axis.axhline(-0.5, color="#777777", lw=0.8, ls=":")
            axis.set_title(f"{truth} truth, {injection}s")
            axis.grid(alpha=0.2)
            if row_index == len(truths) - 1:
                axis.set_xlabel("Mass [GeV]")
            if injection == 0:
                axis.set_ylabel("Median pull")
    figure_legend(fig, axes)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(output_dir / "fixed_median_pull_inclusive_vs_clean.png", dpi=180)
    fig.savefig(output_dir / "fixed_median_pull_inclusive_vs_clean.pdf")
    plt.close(fig)

    fig, axes = plt.subplots(len(truths), 3, figsize=(13.5, 3.25 * len(truths)), sharex=True)
    if len(truths) == 1:
        axes = [axes]
    for row_index, truth in enumerate(truths):
        for injection in range(3):
            axis = axes[row_index][injection]
            selected = [row for row in rows if row["truth"] == truth and row["injected_r"] == injection]
            for model in sorted({row["model"] for row in selected}):
                model_rows = sorted((row for row in selected if row["model"] == model), key=lambda row: row["mass"])
                axis.plot(
                    [row["mass"] for row in model_rows],
                    [100.0 * row["bad_status_fraction"] for row in model_rows],
                    "o-", ms=3, color=colors[model], label=model,
                )
            axis.set_title(f"{truth} truth, {injection}s")
            axis.grid(alpha=0.2)
            if row_index == len(truths) - 1:
                axis.set_xlabel("Mass [GeV]")
            if injection == 0:
                axis.set_ylabel("Bad status [%]")
    figure_legend(fig, axes)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(output_dir / "bad_status_fraction_by_mass.png", dpi=180)
    fig.savefig(output_dir / "bad_status_fraction_by_mass.pdf")
    plt.close(fig)


def write_report(output_dir: Path, specs: Sequence[InputSpec], rows: Sequence[dict], aggregates: Sequence[dict], invalid_rows: Sequence[dict]) -> None:
    inclusive = max_pull_row(rows, "median_pull_inclusive")
    clean = max_pull_row(rows, "median_pull_clean")
    worst_status = max((row for row in rows if row["fit_type"] == "fixed"), key=lambda row: row["bad_status_fraction"])
    accepted = abs(inclusive["median_pull_inclusive"]) < 0.5 and abs(clean["median_pull_clean"]) < 0.5
    categories = {
        spec.tag[:-len(spec.truth)] if spec.tag.endswith(spec.truth) else spec.tag
        for spec in specs
    }
    category = ",".join(sorted(categories))
    toy_counts = {row["nentries"] for row in rows}
    toy_label = str(next(iter(toy_counts))) if len(toy_counts) == 1 else "mixed"

    lines = [
        f"# {category} orthogonal-Dijet {toy_label}-toy closure",
        "",
        "## Inputs",
        "",
    ]
    lines.extend(f"- `{spec.truth}`: `{spec.directory}`" for spec in specs)
    lines.extend([
        "",
        "A good fit status is defined as `fit_status >= 0 && fit_status % 100 == 0`.",
        "The inclusive pull median keeps every toy with finite `r` and positive asymmetric-error denominator.",
        "The clean pull median additionally requires a good fit status.",
        "",
        "## Result",
        "",
        f"- Canonical FitDiagnostics files: {len(rows)}; toy rows: {sum(row['nentries'] for row in rows):,}.",
        f"- Largest fixed-model inclusive `|median pull|`: {abs(inclusive['median_pull_inclusive']):.3f} "
        f"({inclusive['truth']} truth, {inclusive['injection']}, M{inclusive['mass']}, {inclusive['model']}).",
        f"- Largest fixed-model clean `|median pull|`: {abs(clean['median_pull_clean']):.3f} "
        f"({clean['truth']} truth, {clean['injection']}, M{clean['mass']}, {clean['model']}).",
        f"- Worst fixed-file bad-status fraction: {100.0 * worst_status['bad_status_fraction']:.2f}% "
        f"({worst_status['truth']} truth, {worst_status['injection']}, M{worst_status['mass']}, {worst_status['model']}).",
        f"- Rows with invalid asymmetric uncertainty: {len(invalid_rows)}.",
        "",
        "### Status totals",
        "",
        "| Truth | Fit type | Files | Rows | Bad status | Bad fraction | Invalid error |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for row in aggregates:
        lines.append(
            f"| {row['truth']} | {row['fit_type']} | {row['file_count']} | {row['nentries']:,} | "
            f"{row['bad_status_count']:,} | {100.0 * row['bad_status_fraction']:.2f}% | {row['invalid_error_count']} |"
        )
    lines.extend([
        "",
        "## Decision",
        "",
        ("The fixed-model closure passes the `|median pull| < 0.5` criterion in both inclusive and clean summaries."
         if accepted else
         "The fixed-model closure does not pass the `|median pull| < 0.5` criterion in both summaries."),
        "Use the inclusive median as the primary bias result, retain the clean median as a robustness check, and report bad-status fractions explicitly.",
        "Envelope fit status is reported separately and is not substituted for the fixed-model bias criterion.",
        "",
        "## Artifacts",
        "",
        "- `fitdiag_inclusive_clean.csv`: one row per canonical FitDiagnostics file.",
        "- `aggregate_status.csv`: truth and fixed/envelope status totals.",
        "- `status_counts.csv`: exact encoded status counts.",
        "- `invalid_error_rows.csv`: toy rows excluded because the pull denominator is invalid.",
        "- `fixed_median_pull_inclusive_vs_clean.pdf`: fixed-model closure comparison.",
        "- `bad_status_fraction_by_mass.pdf`: status behavior by truth, injection, mass, and model.",
        "",
    ])
    (output_dir / "README.md").write_text("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True, type=parse_input,
                        help="TRUTH:TAG:SETUP_DIR; repeat once per truth model")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--expected-files", type=int, default=198,
                        help="expected canonical files per input setup")
    parser.add_argument("--expected-toys", type=int, default=300,
                        help="expected tree entries per canonical file")
    args = parser.parse_args()

    import ROOT

    ROOT.gROOT.SetBatch(True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summaries = []
    statuses = []
    invalid_rows = []
    for spec in args.input:
        files = canonical_files(spec)
        if len(files) != args.expected_files:
            raise RuntimeError(f"{spec.truth}: found {len(files)} canonical files, expected {args.expected_files}")
        for path, injection, mass, model in files:
            summary, status_rows, bad_errors = summarize_file(
                ROOT, path, spec.truth, injection, mass, model
            )
            if summary["nentries"] != args.expected_toys:
                raise RuntimeError(
                    f"{path}: found {summary['nentries']} entries, expected {args.expected_toys}"
                )
            summaries.append(summary)
            statuses.extend(status_rows)
            invalid_rows.extend(bad_errors)

    summary_fields = [
        "truth", "injection", "injected_r", "mass", "model", "fit_type", "nentries",
        "good_status_count", "bad_status_count", "bad_status_fraction", "valid_error_count",
        "invalid_error_count", "clean_count", "median_r_inclusive", "median_pull_inclusive",
        "median_r_clean", "median_pull_clean", "status_counts", "source_file",
    ]
    status_fields = ["truth", "injection", "mass", "model", "fit_type", "fit_status", "count", "source_file"]
    invalid_fields = [
        "truth", "injection", "mass", "model", "entry", "r", "rErr", "rLoErr", "rHiErr",
        "fit_status", "source_file",
    ]
    aggregate_fields = [
        "truth", "fit_type", "file_count", "nentries", "bad_status_count",
        "bad_status_fraction", "invalid_error_count",
    ]
    aggregates = aggregate_status(summaries)
    write_csv(args.output_dir / "fitdiag_inclusive_clean.csv", summaries, summary_fields)
    write_csv(args.output_dir / "status_counts.csv", statuses, status_fields)
    write_csv(args.output_dir / "invalid_error_rows.csv", invalid_rows, invalid_fields)
    write_csv(args.output_dir / "aggregate_status.csv", aggregates, aggregate_fields)
    make_plots(summaries, args.output_dir)
    write_report(args.output_dir, args.input, summaries, aggregates, invalid_rows)
    print(f"Wrote {len(summaries)} file summaries and {len(invalid_rows)} invalid-error rows to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
