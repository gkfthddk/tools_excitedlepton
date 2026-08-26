#!/usr/bin/env python3
"""Validate recovered 2016 counting cards and AsymptoticLimits outputs.

The published JHEP tables are the authority for rounded event counts and
systematic assignments.  AN-2017/338 v15 Figure 19 is used only as the
reference for the historical asymptotic curve.  The final publication curve
uses full CLs and is retained as a method-difference diagnostic.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from typing import Any


MASSES = (250, 500, 750, 1000, 1250, 2000, 2500, 3000, 3500, 4000, 4500, 5000)
CHANNEL_DIR = {"eeg": "2016e", "mmg": "2016m"}
QUANTILES = {
    -1.0: "observed_fb",
    0.025: "expected_minus2sigma_fb",
    0.16: "expected_minus1sigma_fb",
    0.5: "expected_median_fb",
    0.84: "expected_plus1sigma_fb",
    0.975: "expected_plus2sigma_fb",
}


def parse_args() -> argparse.Namespace:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cards-base",
        type=Path,
        default=Path(
            "/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/"
            "230621_limit_updates"
        ),
    )
    parser.add_argument(
        "--results-base", type=Path, default=Path("/tmp/llgm_2016_reproduction")
    )
    parser.add_argument(
        "--reference-dir", type=Path, default=here / "full_run2"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=here / "full_run2" / "2016_validation"
    )
    parser.add_argument(
        "--an-curve-tolerance-percent",
        type=float,
        default=6.0,
        help="Tolerance for vector-digitized AN v15 asymptotic curve values",
    )
    return parser.parse_args()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write empty table: {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def optional_float(value: str) -> float | None:
    return None if value == "" else float(value)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_card(path: Path) -> dict[str, Any]:
    observation: int | None = None
    rates: list[float] | None = None
    nuisances: dict[str, list[str]] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        fields = raw.split()
        if not fields or fields[0].startswith("#"):
            continue
        if fields[0] == "observation":
            observation = int(float(fields[1]))
        elif fields[0] == "rate":
            rates = [float(value) for value in fields[1:]]
        elif len(fields) >= 5 and fields[1] == "lnN":
            nuisances[fields[0]] = fields[2:5]
    if observation is None or rates is None or len(rates) != 3:
        raise ValueError(f"Malformed counting card: {path}")
    return {"observation": observation, "rates": rates, "nuisances": nuisances}


def load_limits(path: Path) -> dict[str, float]:
    try:
        import uproot
    except ImportError as exc:
        raise RuntimeError("Run this validator in the llgm Python environment (uproot required)") from exc

    with uproot.open(path) as root_file:
        arrays = root_file["limit"].arrays(["limit", "quantileExpected"], library="np")
    output: dict[str, float] = {}
    for quantile, value in zip(arrays["quantileExpected"], arrays["limit"]):
        key = min(QUANTILES, key=lambda target: abs(float(quantile) - target))
        if abs(float(quantile) - key) > 0.002:
            raise ValueError(f"Unexpected quantile {quantile} in {path}")
        output[QUANTILES[key]] = float(value)
    if set(output) != set(QUANTILES.values()):
        raise ValueError(f"Missing quantiles in {path}: {sorted(output)}")
    if not all(math.isfinite(value) and value > 0 for value in output.values()):
        raise ValueError(f"Non-finite or non-positive limit in {path}")
    expected = [
        output["expected_minus2sigma_fb"],
        output["expected_minus1sigma_fb"],
        output["expected_median_fb"],
        output["expected_plus1sigma_fb"],
        output["expected_plus2sigma_fb"],
    ]
    if expected != sorted(expected):
        raise ValueError(f"Expected quantiles are not ordered in {path}")
    return output


def percent_delta(value: float, reference: float | None) -> float | None:
    if reference is None:
        return None
    return 100.0 * (value / reference - 1.0)


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    card_reference = read_csv(args.reference_dir / "2016_publication_card_reference.csv")
    nuisance_reference = read_csv(
        args.reference_dir / "2016_publication_nuisance_reference.csv"
    )
    curve_reference = {
        (row["channel"], int(row["mass_GeV"])): row
        for row in read_csv(args.reference_dir / "2016_limit_curve_reference.csv")
    }

    cards: dict[tuple[str, int], dict[str, Any]] = {}
    card_rows: list[dict[str, Any]] = []
    for reference in card_reference:
        channel = reference["channel"]
        mass = int(reference["mass_GeV"])
        card_path = args.cards_base / CHANNEL_DIR[channel] / f"datacard_m{mass}.txt"
        card = parse_card(card_path)
        cards[channel, mass] = card
        signal, prompt, jet = card["rates"]
        publication_eff = optional_float(reference["publication_acceptance_efficiency"])
        checks = {
            "observation": card["observation"]
            == int(reference["publication_observation"]),
            "prompt_rounded": round(prompt, 1) == float(reference["publication_prompt"]),
            "jet_rounded": round(jet, 1) == float(reference["publication_jet"]),
            "acceptance_efficiency_rounded": publication_eff is None
            or round(signal / 35.9, 2) == publication_eff,
        }
        card_rows.append(
            {
                "channel": channel,
                "mass_GeV": mass,
                "card_sha256": sha256(card_path),
                "card_observation": card["observation"],
                "publication_observation": reference["publication_observation"],
                "card_prompt": prompt,
                "publication_prompt_rounded": reference["publication_prompt"],
                "card_jet": jet,
                "publication_jet_rounded": reference["publication_jet"],
                "card_acceptance_efficiency": signal / 35.9,
                "publication_acceptance_efficiency_rounded": reference[
                    "publication_acceptance_efficiency"
                ],
                "publication_rounding_checks_pass": all(checks.values()),
            }
        )

    nuisance_rows: list[dict[str, Any]] = []
    for reference in nuisance_reference:
        channel = reference["channel"]
        nuisance = reference["card_nuisance"]
        values = cards[channel, 250]["nuisances"].get(nuisance)
        if values is None:
            raise ValueError(f"Missing nuisance {nuisance} in {channel} card")
        indices = {"signal": 0, "prompt": 1, "jet": 2}
        measured: list[float] = []
        for process in reference["processes"].split(";"):
            factor = values[indices[process]]
            if factor == "-":
                raise ValueError(f"Nuisance {nuisance} missing for {channel} {process}")
            measured.append(100.0 * (float(factor) - 1.0))
        if max(measured) - min(measured) > 1e-9:
            raise ValueError(f"Inconsistent process factors for {channel} {nuisance}")
        card_percent = measured[0]
        publication_percent = float(reference["publication_percent"])
        nuisance_rows.append(
            {
                "channel": channel,
                "publication_source": reference["publication_source"],
                "card_nuisance": nuisance,
                "processes": reference["processes"],
                "card_percent": round(card_percent, 6),
                "publication_percent": publication_percent,
                "delta_percentage_points": round(card_percent - publication_percent, 6),
                "matches_publication": abs(card_percent - publication_percent) < 1e-6,
            }
        )

    limit_rows: list[dict[str, Any]] = []
    for channel, directory in CHANNEL_DIR.items():
        for mass in MASSES:
            root_path = (
                args.results_base
                / directory
                / f"higgsCombine.{directory}.AsymptoticLimits.mH{mass}.root"
            )
            limits = load_limits(root_path)
            reference = curve_reference[channel, mass]
            an_expected = optional_float(reference["an_v15_asymptotic_expected_fb"])
            an_observed = optional_float(reference["an_v15_asymptotic_observed_fb"])
            publication_expected = optional_float(reference["publication_full_cls_expected_fb"])
            publication_observed = optional_float(reference["publication_full_cls_observed_fb"])
            expected_an_delta = percent_delta(limits["expected_median_fb"], an_expected)
            observed_an_delta = percent_delta(limits["observed_fb"], an_observed)
            limit_rows.append(
                {
                    "channel": channel,
                    "mass_GeV": mass,
                    **{key: round(value, 9) for key, value in limits.items()},
                    "an_v15_asymptotic_expected_fb": an_expected,
                    "expected_vs_an_percent": None
                    if expected_an_delta is None
                    else round(expected_an_delta, 3),
                    "an_v15_asymptotic_observed_fb": an_observed,
                    "observed_vs_an_percent": None
                    if observed_an_delta is None
                    else round(observed_an_delta, 3),
                    "publication_full_cls_expected_fb": publication_expected,
                    "expected_vs_publication_full_cls_percent": None
                    if publication_expected is None
                    else round(
                        percent_delta(limits["expected_median_fb"], publication_expected), 3
                    ),
                    "publication_full_cls_observed_fb": publication_observed,
                    "observed_vs_publication_full_cls_percent": None
                    if publication_observed is None
                    else round(percent_delta(limits["observed_fb"], publication_observed), 3),
                }
            )

    card_failures = sum(not row["publication_rounding_checks_pass"] for row in card_rows)
    nuisance_mismatches = [row for row in nuisance_rows if not row["matches_publication"]]
    an_deltas = [
        abs(float(row[key]))
        for row in limit_rows
        for key in ("expected_vs_an_percent", "observed_vs_an_percent")
        if row[key] is not None
    ]
    max_an_delta = max(an_deltas)
    reproduction_pass = (
        card_failures == 0 and max_an_delta <= args.an_curve_tolerance_percent
    )
    summary = {
        "cards_checked": len(card_rows),
        "publication_rounding_failures": card_failures,
        "nuisances_checked": len(nuisance_rows),
        "publication_nuisance_mismatches": len(nuisance_mismatches),
        "nuisance_mismatch_names": [
            f"{row['channel']}:{row['card_nuisance']}" for row in nuisance_mismatches
        ],
        "limit_points_checked": len(limit_rows),
        "finite_ordered_limit_points": len(limit_rows),
        "max_abs_an_v15_curve_delta_percent": round(max_an_delta, 3),
        "an_curve_tolerance_percent": args.an_curve_tolerance_percent,
        "asymptotic_reproduction_status": "pass" if reproduction_pass else "fail",
        "authoritative_model_status": "review_required"
        if nuisance_mismatches
        else "validated",
        "method_note": (
            "The final publication curve uses full CLs. Differences between that curve and "
            "these AsymptoticLimits outputs are diagnostic and are not used for the pass/fail "
            "decision."
        ),
    }

    write_csv(args.output_dir / "card_vs_publication.csv", card_rows)
    write_csv(args.output_dir / "nuisance_vs_publication.csv", nuisance_rows)
    write_csv(args.output_dir / "limit_reproduction.csv", limit_rows)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0 if reproduction_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
