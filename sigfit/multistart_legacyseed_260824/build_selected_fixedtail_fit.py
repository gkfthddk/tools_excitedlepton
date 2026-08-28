#!/usr/bin/env python3
"""Build new fixed-tail likelihood fit tables from the validated full A/B."""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import ROOT


LABELS = ("17Estar", "17Mustar", "18Estar", "18Mustar")
EXPECTED_MASSES = tuple(range(250, 5001, 250)) + (5500, 6000)
FIT_TAG = "AN_260826_fixedtail_likelihood_v1"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def parameter_error(root_path: Path, name: str) -> float:
    root_file = ROOT.TFile.Open(str(root_path))
    if not root_file or root_file.IsZombie():
        raise RuntimeError(f"cannot open {root_path}")
    result = root_file.Get("fit_result")
    if not result:
        root_file.Close()
        raise RuntimeError(f"missing fit_result in {root_path}")
    parameter = result.floatParsFinal().find(name)
    if not parameter:
        root_file.Close()
        raise RuntimeError(f"missing floating parameter {name} in {root_path}")
    error = float(parameter.getError())
    root_file.Close()
    return error


def plot_parameters(label: str, rows: list[dict[str, object]], output: Path) -> None:
    masses = [int(row["mass_GeV"]) for row in rows]
    colors = ["#c9475b" if row["selected_seed"] == "final" else "#477fb3" for row in rows]
    panels = (
        ("mean", "CB mean [GeV]", "mean_error"),
        ("sigma", "CB width [GeV]", "sigma_error"),
        ("Gsigma", "Gaussian width [GeV]", "Gsigma_error"),
        ("alpha", "Fixed alpha", None),
        ("n", "Fixed n", None),
    )
    fig, axes = plt.subplots(3, 2, figsize=(11, 11), constrained_layout=True)
    for axis, (field, ylabel, error_field) in zip(axes.flat, panels):
        values = [float(row[field]) for row in rows]
        if error_field:
            errors = [float(row[error_field]) for row in rows]
            axis.errorbar(masses, values, yerr=errors, fmt="none", ecolor="#555555", lw=1)
        axis.scatter(masses, values, c=colors, s=28, zorder=3)
        axis.set_xlabel("M* [GeV]")
        axis.set_ylabel(ylabel)
        axis.grid(alpha=0.25)
    legend_axis = axes.flat[-1]
    legend_axis.axis("off")
    legend_axis.scatter([], [], color="#c9475b", label="260710 tail")
    legend_axis.scatter([], [], color="#477fb3", label="legacy tail")
    legend_axis.legend(loc="center", frameon=False)
    fig.suptitle(f"{label}: selected fixed-tail likelihood fit")
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()

    if args.output_dir.exists():
        raise RuntimeError(f"output directory already exists: {args.output_dir}")

    selected = read_tsv(args.run_dir / "selected.tsv")
    comparisons = read_tsv(args.run_dir / "comparison.tsv")
    if len(selected) != 88 or len(comparisons) != 88:
        raise RuntimeError("expected 88 selected and comparison rows")
    comparison_by_key = {
        (row["year_channel"], int(row["mass_GeV"])): row for row in comparisons
    }

    output_rows: list[dict[str, object]] = []
    for row in selected:
        label = row["year_channel"]
        mass = int(row["mass_GeV"])
        if row["selection_status"] != "strict_valid" or int(row["valid"]) != 1:
            raise RuntimeError(f"{label} M{mass}: selected fit is not strict-valid")
        comparison = comparison_by_key[(label, mass)]
        selected_nll = float(row["min_nll"])
        if int(comparison["legacy_valid"]) == 1:
            legacy_nll = float(comparison["legacy_min_nll"])
            if selected_nll > legacy_nll + 1.0e-6:
                raise RuntimeError(f"{label} M{mass}: selection is worse than legacy")

        root_path = Path(row["result_root"])
        output_row: dict[str, object] = dict(row)
        output_row["selected_seed"] = row["seed"]
        output_row["mean_error"] = parameter_error(root_path, "mean")
        output_row["sigma_error"] = parameter_error(root_path, "sigma")
        output_row["Gsigma_error"] = parameter_error(root_path, "Gsigma")
        output_row["alpha_error"] = 0.0
        output_row["n_error"] = 0.0
        output_rows.append(output_row)

    output_rows.sort(key=lambda row: (str(row["year_channel"]), int(row["mass_GeV"])))
    args.output_dir.mkdir(parents=True)
    fit_dir = args.output_dir / "fit_results"
    plot_dir = args.output_dir / "selected_fit_plots"
    parameter_dir = args.output_dir / "parameter_plots"
    fit_dir.mkdir()
    plot_dir.mkdir()
    parameter_dir.mkdir()

    manifest_fields = list(output_rows[0])
    with (args.output_dir / "selected_fit_manifest.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=manifest_fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(output_rows)

    for label in LABELS:
        label_rows = [row for row in output_rows if row["year_channel"] == label]
        masses = tuple(int(row["mass_GeV"]) for row in label_rows)
        if masses != EXPECTED_MASSES:
            raise RuntimeError(f"{label}: unexpected mass grid {masses}")
        table = fit_dir / f"{FIT_TAG}mllg{label}fitResult.txt"
        with table.open("w") as handle:
            for row in label_rows:
                values = (
                    int(row["mass_GeV"]),
                    float(row["fit_min_GeV"]),
                    float(row["fit_max_GeV"]),
                    float(row["n"]),
                    float(row["n_error"]),
                    float(row["mean"]),
                    float(row["mean_error"]),
                    float(row["sigma"]),
                    float(row["sigma_error"]),
                    float(row["alpha"]),
                    float(row["alpha_error"]),
                    float(row["Gsigma"]),
                    float(row["Gsigma_error"]),
                )
                handle.write("\t".join(f"{value:.12g}" for value in values) + "\n")

                source_png = Path(str(row["plot_png"]))
                target_stem = f"{label}_m{int(row['mass_GeV'])}_{row['selected_seed']}"
                shutil.copy2(source_png, plot_dir / f"{target_stem}.png")
                source_pdf = source_png.with_suffix(".pdf")
                if source_pdf.exists():
                    shutil.copy2(source_pdf, plot_dir / f"{target_stem}.pdf")
        plot_parameters(
            label,
            label_rows,
            parameter_dir / f"{label}_selected_parameters.png",
        )

    final_count = sum(row["selected_seed"] == "final" for row in output_rows)
    legacy_count = len(output_rows) - final_count
    readme = f"""# {FIT_TAG}

This directory is a new constrained signal fit derived from the complete
fixed-tail likelihood A/B in `{args.run_dir}`.

- Function: log-stable evaluation of the legacy one-sided CB convolved with a
  Gaussian.
- Fit: positive-weight unbinned likelihood with `SumW2Error(true)`.
- Floating per mass: `mean`, `sigma`, and `Gsigma`.
- Fixed per mass: `alpha` and `n` from either the 260710 or legacy tail table.
- Selection: lowest weighted unbinned NLL among strict-valid candidates.
- Selected tails: 260710={final_count}, legacy={legacy_count}.
- All 88 selected fits have status 0, covariance quality 3, and no floating
  parameter at a configured boundary.

The zero `alpha` and `n` errors in the fit tables mean that those parameters
were fixed. They are not estimates of zero tail uncertainty. This candidate
has not yet been promoted to a Combine workspace or final analysis model.
"""
    (args.output_dir / "README.md").write_text(readme)
    print(f"wrote {args.output_dir}")
    print(f"selected tails: 260710={final_count}, legacy={legacy_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
