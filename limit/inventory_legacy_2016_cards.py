#!/usr/bin/env python3
"""Inventory recovered legacy 2016 counting cards for Full Run 2 review.

The generated manifest is deliberately marked ``recovered`` rather than
``validated``. It is an immutable input inventory, not authorization to run a
Full Run 2 statistical combination.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

try:
    from limit.prepare_full_run2_combination import ValidationError, file_sha256, parse_nuisances
except ModuleNotFoundError:  # Direct execution: python3 limit/inventory_legacy_2016_cards.py
    from prepare_full_run2_combination import ValidationError, file_sha256, parse_nuisances


COMMON_MASSES_GEV = (250, 500, 750, 1000, 1250, 2000, 2500, 3000, 3500, 4000, 4500, 5000)
CHANNEL_DIRECTORIES = {"eeg": "2016e", "mmg": "2016m"}


@dataclass(frozen=True)
class RecoveredCard:
    channel: str
    mass_GeV: int
    card_path: Path
    sha256: str
    observation: float
    signal_rate: float
    nuisance_signature: tuple[tuple[str, str], ...]


def _first_numeric_after(label: str, text: str, path: Path) -> float:
    match = re.search(rf"(?m)^\s*{re.escape(label)}\s+([^\s#]+)", text)
    if not match:
        raise ValidationError(f"{path}: missing {label} value")
    try:
        return float(match.group(1))
    except ValueError as exc:
        raise ValidationError(f"{path}: non-numeric {label} value {match.group(1)!r}") from exc


def inventory_cards(base: Path, masses: Sequence[int] = COMMON_MASSES_GEV) -> list[RecoveredCard]:
    base = base.expanduser().resolve()
    recovered: list[RecoveredCard] = []
    for channel, directory in CHANNEL_DIRECTORIES.items():
        expected_signature: tuple[tuple[str, str], ...] | None = None
        for mass in masses:
            card = base / directory / f"datacard_m{mass}.txt"
            if not card.is_file():
                raise ValidationError(f"missing recovered 2016 card: {card}")
            text = card.read_text()
            observation = _first_numeric_after("observation", text, card)
            signal_rate = _first_numeric_after("rate", text, card)
            if observation < 0:
                raise ValidationError(f"{card}: counting-card observation must be non-negative")
            if signal_rate <= 0:
                raise ValidationError(f"{card}: signal rate must be positive")
            signature = tuple(sorted(parse_nuisances(card).items()))
            if expected_signature is None:
                expected_signature = signature
            elif signature != expected_signature:
                raise ValidationError(
                    f"{card}: nuisance name/type signature differs within the {channel} grid"
                )
            recovered.append(
                RecoveredCard(
                    channel=channel,
                    mass_GeV=mass,
                    card_path=card,
                    sha256=file_sha256(card),
                    observation=observation,
                    signal_rate=signal_rate,
                    nuisance_signature=signature,
                )
            )
    return recovered


def write_manifest(
    cards: Sequence[RecoveredCard],
    output: Path,
    analysis_id: str,
    luminosity_fb: float,
) -> None:
    if output.exists():
        raise ValidationError(f"output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "channel", "mass_GeV", "card_path", "sha256", "analysis_id",
                "luminosity_fb", "verification_status",
            )
        )
        for card in cards:
            writer.writerow(
                (
                    card.channel, card.mass_GeV, card.card_path, card.sha256,
                    analysis_id, f"{luminosity_fb:g}", "recovered",
                )
            )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--legacy-base", required=True, type=Path,
        help="legacy 230621_limit_updates directory containing 2016e/ and 2016m/",
    )
    parser.add_argument("--output", required=True, type=Path, help="new recovered-card manifest TSV")
    parser.add_argument(
        "--analysis-id", default="legacy-230621-recovered-provenance-pending",
        help="provisional provenance label; replace only after publication/model verification",
    )
    parser.add_argument("--luminosity-fb", type=float, default=35.9)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.luminosity_fb <= 0:
            raise ValidationError("--luminosity-fb must be positive")
        cards = inventory_cards(args.legacy_base)
        write_manifest(cards, args.output, args.analysis_id, args.luminosity_fb)
        channels = ", ".join(
            f"{channel}={sum(card.channel == channel for card in cards)}"
            for channel in sorted(CHANNEL_DIRECTORIES)
        )
        print(f"Inventoried {len(cards)} recovered cards ({channels}) through 5000 GeV.")
        print(f"Wrote {args.output} with verification_status=recovered.")
        print("Review provenance, normalization, and nuisance correlations before changing it to validated.")
        return 0
    except (OSError, ValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
