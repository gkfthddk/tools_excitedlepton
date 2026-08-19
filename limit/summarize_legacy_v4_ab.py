#!/usr/bin/env python3
"""Summarize the controlled legacy-to-v4 expected-limit decomposition."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import uproot


CASES = ("ll", "fl", "fs", "fv")
CASE_LABELS = {
    "ll": "legacy signal + legacy nuisances",
    "fl": "final signal + legacy nuisances",
    "fs": "final signal + v4 scale/res nuisances",
    "fv": "final signal + full v4 nuisances",
}
CHANNELS = ("eeg", "mmg")
MASSES = (250, 500)
QUANTILES = (
    ("exp_m2s", 0.025),
    ("exp_m1s", 0.16),
    ("exp_median", 0.5),
    ("exp_p1s", 0.84),
    ("exp_p2s", 0.975),
)
FAILURE_PATTERNS = (
    "MultiDimFit failed",
    "Initial minimization failed",
    "Minimization ended with latest status != 0 or 1",
)


def read_limits(path: Path) -> dict[str, float]:
    if not path.is_file():
        raise RuntimeError(f"missing limit output: {path}")
    with uproot.open(path) as root_file:
        arrays = root_file["limit"].arrays(["limit", "quantileExpected"], library="np")
    result = {}
    for name, target in QUANTILES:
        matches = np.flatnonzero(
            np.isclose(arrays["quantileExpected"], target, rtol=0, atol=5e-4)
        )
        if len(matches) != 1:
            raise RuntimeError(f"{path}: expected one {target} quantile, found {len(matches)}")
        result[name] = float(arrays["limit"][matches[0]])
    values = [result[name] for name, _ in QUANTILES]
    if not all(np.isfinite(values)) or values != sorted(values):
        raise RuntimeError(f"{path}: expected limits are not finite and ordered")
    return result


def validate_log(path: Path) -> None:
    if not path.is_file():
        raise RuntimeError(f"missing Combine log: {path}")
    text = path.read_text(errors="replace")
    found = [pattern for pattern in FAILURE_PATTERNS if pattern in text]
    if found:
        raise RuntimeError(f"{path}: fit-failure signatures: {found}")


def make_plot(rows: list[dict[str, object]], output_prefix: Path) -> None:
    import matplotlib.pyplot as plt

    keys = ("legacy_external", *CASES, "v4_external")
    labels = {
        "legacy_external": "legacy 230726",
        **CASE_LABELS,
        "v4_external": "v4 robust",
    }
    colors = {
        "legacy_external": "#555555",
        "ll": "#4C78A8",
        "fl": "#F58518",
        "fs": "#54A24B",
        "fv": "#B43E8F",
        "v4_external": "#111111",
    }
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.4), sharex="col")
    for column, channel in enumerate(CHANNELS):
        selected = sorted(
            (row for row in rows if row["channel"] == channel),
            key=lambda row: int(row["mass_GeV"]),
        )
        masses = [int(row["mass_GeV"]) for row in selected]
        baseline = [float(row["ll_median_fb"]) for row in selected]
        for key in keys:
            values = [float(row[f"{key}_median_fb"]) for row in selected]
            axes[0, column].plot(
                masses, values, marker="o", linewidth=1.7, color=colors[key], label=labels[key]
            )
            axes[1, column].plot(
                masses,
                [value / base for value, base in zip(values, baseline)],
                marker="o",
                linewidth=1.7,
                color=colors[key],
            )
        axes[0, column].set_title(channel)
        axes[0, column].set_ylabel("Expected median limit [fb]")
        axes[0, column].grid(axis="y", alpha=0.3)
        axes[1, column].axhline(1.0, color="#333333", linewidth=1.0)
        axes[1, column].set_ylabel("Ratio to ll")
        axes[1, column].set_xlabel("Mass [GeV]")
        axes[1, column].set_xticks(MASSES)
        axes[1, column].grid(axis="y", alpha=0.3)
    axes[0, 1].legend(frameon=False, fontsize=8)
    fig.suptitle("Legacy to v4 expected-limit decomposition")
    fig.tight_layout()
    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_prefix.with_suffix(".png"), dpi=200)
    fig.savefig(output_prefix.with_suffix(".pdf"))
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    script_dir = Path(__file__).resolve().parent
    production = script_dir / "AN260710_limit_20260710"
    parser.add_argument("--base-dir", type=Path, default=production / "legacy_v4_ab")
    parser.add_argument(
        "--legacy-output-base",
        type=Path,
        default=Path(
            "/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/"
            "230621_limit_updates/Combine1718"
        ),
    )
    parser.add_argument("--v4-output-base", type=Path, default=production / "outputs_v4_robust")
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args()

    rows = []
    long_rows = []
    for channel in CHANNELS:
        legacy_dir = args.legacy_output_base / f"230726_{channel}_250_9000"
        for mass in MASSES:
            case_values = {}
            for case_name in CASES:
                root_path = (
                    args.base_dir
                    / "outputs"
                    / case_name
                    / channel
                    / f"higgsCombineTest.AsymptoticLimits.{channel}{mass}.root"
                )
                log_path = (
                    args.base_dir
                    / "outputs"
                    / case_name
                    / channel
                    / "logs"
                    / f"combine_{channel}_{mass}.log"
                )
                validate_log(log_path)
                case_values[case_name] = read_limits(root_path)
                long_rows.append(
                    {
                        "source": case_name,
                        "description": CASE_LABELS[case_name],
                        "channel": channel,
                        "mass_GeV": mass,
                        **case_values[case_name],
                        "root_file": str(root_path.resolve()),
                    }
                )

            legacy_path = legacy_dir / f"higgsCombineTest.AsymptoticLimits.mmg{mass}.root"
            v4_path = (
                args.v4_output_base
                / channel
                / f"higgsCombineTest.AsymptoticLimits.{channel}{mass}.root"
            )
            legacy = read_limits(legacy_path)
            v4 = read_limits(v4_path)
            for source, description, values, path in (
                ("legacy_external", "legacy 230726 output", legacy, legacy_path),
                ("v4_external", "v4 robust output", v4, v4_path),
            ):
                long_rows.append(
                    {
                        "source": source,
                        "description": description,
                        "channel": channel,
                        "mass_GeV": mass,
                        **values,
                        "root_file": str(path.resolve()),
                    }
                )

            medians = {name: values["exp_median"] for name, values in case_values.items()}
            rows.append(
                {
                    "channel": channel,
                    "mass_GeV": mass,
                    "legacy_external_median_fb": legacy["exp_median"],
                    **{f"{name}_median_fb": medians[name] for name in CASES},
                    "v4_external_median_fb": v4["exp_median"],
                    "ll_over_legacy_external": medians["ll"] / legacy["exp_median"],
                    "fl_over_ll_signal_effect": medians["fl"] / medians["ll"],
                    "fs_over_fl_shape_syst_effect": medians["fs"] / medians["fl"],
                    "fv_over_fs_remaining_syst_effect": medians["fv"] / medians["fs"],
                    "v4_external_over_fv": v4["exp_median"] / medians["fv"],
                    "fv_over_ll_total_controlled": medians["fv"] / medians["ll"],
                    "v4_external_over_legacy_external": v4["exp_median"] / legacy["exp_median"],
                }
            )

    summary_dir = args.base_dir / "summary"
    summary_dir.mkdir(parents=True, exist_ok=True)
    output_prefix = summary_dir / "legacy_v4_ab"
    with output_prefix.with_suffix(".csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    with (summary_dir / "legacy_v4_ab_long.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=long_rows[0].keys())
        writer.writeheader()
        writer.writerows(long_rows)
    if not args.no_plot:
        make_plot(rows, output_prefix)
    print(f"Wrote {output_prefix.with_suffix('.csv')} ({len(rows)} rows)")
    print(f"Wrote {summary_dir / 'legacy_v4_ab_long.csv'} ({len(long_rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
