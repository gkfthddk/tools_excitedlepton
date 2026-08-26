#!/usr/bin/env python3
"""Audit 2016 cards and prepare a guarded Full Run 2 combination.

This tool refuses to infer nuisance correlations. By default, a validated 2016
manifest is required. A deliberately separate provisional mode permits a
workflow test while keeping the resulting cards ineligible for physics use.
An explicit classification of every 2016 nuisance is always required before
the tool calls ``combineCards.py``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


CHANNELS = {"eeg", "mmg"}
SHAPE_TYPES = {"shape", "shapeN", "shapeN2", "shapeU"}
SCOPED_RENAME_TYPES = {"lnN", *SHAPE_TYPES}
NUISANCE_TYPES = {
    "lnN", "lnU", "gmN", "gmM", *SHAPE_TYPES, "param", "flatParam",
    "discrete", "rateParam", "extArg", "constr", "trG", "unif", "dFD", "dFD2",
}

LUMINOSITY_POLICY_NAME = "twiki-3param-2016-2018"
LUMINOSITY_POLICY_SOURCE = "CMS luminosity Twiki recommendation supplied by the analysis team"
LUMINOSITY_SOURCE_ROWS = {
    "2016": {"lumi": ("1.025", "1.025", "-")},
    "1718": {
        "lumi_2017": ("1.0222", "-", "-", "-"),
        "lumi_2018": ("-", "-", "1.0249", "-"),
        "lumi_cor1718": ("1.006", "-", "1.002", "-"),
    },
}
LUMINOSITY_REPLACEMENT_ROWS = {
    "2016": (
        ("lumi_13TeV_1516_I", ("1.0118", "1.0118", "-")),
        ("lumi_13TeV_151617_I", ("1.0004", "1.0004", "-")),
        ("lumi_13TeV_15161718_I", ("1.0035", "1.0035", "-")),
    ),
    "1718": (
        ("lumi_13TeV_151617_I", ("1.0055", "-", "-", "-")),
        ("lumi_13TeV_15161718_I", ("1.0061", "-", "1.0084", "-")),
    ),
}


class ValidationError(RuntimeError):
    """Raised when an input is unsafe to combine."""


@dataclass(frozen=True)
class ManifestEntry:
    channel: str
    mass_GeV: int
    card_path: Path
    sha256: str
    analysis_id: str
    luminosity_fb: float
    verification_status: str


@dataclass(frozen=True)
class PolicyEntry:
    channel: str
    nuisance_2016: str
    nuisance_1718: str
    relationship: str
    output_name_2016: str
    rationale: str


@dataclass(frozen=True)
class PreparedCard:
    channel: str
    mass_GeV: int
    card_2016: str
    card_1718: str
    output_card: str
    nuisance_edits: tuple[str, ...]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_tsv(path: Path, required: set[str]) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        reader = csv.DictReader(
            (line for line in handle if line.strip() and not line.lstrip().startswith("#")),
            delimiter="\t",
        )
        fields = set(reader.fieldnames or [])
        missing = required - fields
        if missing:
            raise ValidationError(f"{path}: missing TSV columns: {', '.join(sorted(missing))}")
        return [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def load_manifest(
    path: Path,
    expected_lumi: float,
    lumi_tolerance: float,
    required_status: str = "validated",
) -> dict[tuple[str, int], ManifestEntry]:
    required = {
        "channel", "mass_GeV", "card_path", "sha256", "analysis_id",
        "luminosity_fb", "verification_status",
    }
    entries: dict[tuple[str, int], ManifestEntry] = {}
    for row_number, row in enumerate(_read_tsv(path, required), start=2):
        try:
            channel = row["channel"]
            mass = int(row["mass_GeV"])
            luminosity = float(row["luminosity_fb"])
        except ValueError as exc:
            raise ValidationError(f"{path}:{row_number}: invalid numeric field") from exc
        card = Path(row["card_path"]).expanduser()
        if not card.is_absolute():
            card = (path.parent / card).resolve()
        entry = ManifestEntry(
            channel=channel,
            mass_GeV=mass,
            card_path=card,
            sha256=row["sha256"].lower(),
            analysis_id=row["analysis_id"],
            luminosity_fb=luminosity,
            verification_status=row["verification_status"].lower(),
        )
        key = (channel, mass)
        if channel not in CHANNELS:
            raise ValidationError(f"{path}:{row_number}: unsupported channel {channel!r}")
        if mass <= 0 or luminosity <= 0:
            raise ValidationError(f"{path}:{row_number}: mass and luminosity must be positive")
        if key in entries:
            raise ValidationError(f"{path}:{row_number}: duplicate channel/mass {key}")
        if entry.verification_status != required_status:
            raise ValidationError(
                f"{path}:{row_number}: verification_status must be {required_status!r}"
            )
        if not entry.analysis_id:
            raise ValidationError(f"{path}:{row_number}: analysis_id is required")
        if abs(luminosity - expected_lumi) > lumi_tolerance:
            raise ValidationError(
                f"{path}:{row_number}: luminosity {luminosity:g} fb^-1 does not match "
                f"the expected 2016 value {expected_lumi:g} +/- {lumi_tolerance:g}"
            )
        if not re.fullmatch(r"[0-9a-f]{64}", entry.sha256):
            raise ValidationError(f"{path}:{row_number}: sha256 must contain 64 hexadecimal characters")
        if not card.is_file():
            raise ValidationError(f"{path}:{row_number}: 2016 card does not exist: {card}")
        actual_hash = file_sha256(card)
        if actual_hash != entry.sha256:
            raise ValidationError(
                f"{path}:{row_number}: SHA-256 mismatch for {card}; "
                f"expected {entry.sha256}, got {actual_hash}"
            )
        entries[key] = entry
    if not entries:
        raise ValidationError(f"{path}: manifest has no data rows")
    return entries


def load_policy(path: Path) -> dict[tuple[str, str, str], PolicyEntry]:
    required = {
        "channel", "nuisance_2016", "nuisance_1718", "relationship",
        "output_name_2016", "rationale",
    }
    entries: dict[tuple[str, str, str], PolicyEntry] = {}
    for row_number, row in enumerate(_read_tsv(path, required), start=2):
        entry = PolicyEntry(
            channel=row["channel"],
            nuisance_2016=row["nuisance_2016"],
            nuisance_1718=row["nuisance_1718"],
            relationship=row["relationship"].lower(),
            output_name_2016=row["output_name_2016"],
            rationale=row["rationale"],
        )
        key = (entry.channel, entry.nuisance_2016, entry.nuisance_1718)
        if entry.channel not in CHANNELS:
            raise ValidationError(f"{path}:{row_number}: unsupported channel {entry.channel!r}")
        if not entry.nuisance_2016 or not entry.rationale:
            raise ValidationError(f"{path}:{row_number}: 2016 nuisance name and rationale are required")
        if entry.relationship not in {"correlated", "uncorrelated", "independent"}:
            raise ValidationError(
                f"{path}:{row_number}: relationship must be correlated, "
                "uncorrelated, or independent"
            )
        if entry.relationship == "independent":
            if entry.nuisance_1718 or entry.output_name_2016:
                raise ValidationError(
                    f"{path}:{row_number}: independent rows must leave nuisance_1718 "
                    "and output_name_2016 empty"
                )
        elif not entry.nuisance_1718:
            raise ValidationError(f"{path}:{row_number}: nuisance_1718 is required for mapped rows")
        if entry.relationship == "correlated" and entry.output_name_2016:
            raise ValidationError(f"{path}:{row_number}: correlated rows must leave output_name_2016 empty")
        if entry.relationship == "uncorrelated":
            if entry.nuisance_2016 != entry.nuisance_1718:
                raise ValidationError(
                    f"{path}:{row_number}: uncorrelated rows must describe an actual "
                    "same-name collision"
                )
            if not entry.output_name_2016 or entry.output_name_2016 == entry.nuisance_1718:
                raise ValidationError(
                    f"{path}:{row_number}: uncorrelated rows require a distinct output_name_2016"
                )
        if key in entries:
            raise ValidationError(f"{path}:{row_number}: duplicate policy row {key}")
        entries[key] = entry
    sources: dict[tuple[str, str], PolicyEntry] = {}
    for entry in entries.values():
        source_key = (entry.channel, entry.nuisance_2016)
        if source_key in sources:
            raise ValidationError(
                f"{path}: ambiguous policy for 2016 nuisance {entry.nuisance_2016!r} "
                f"in {entry.channel}"
            )
        sources[source_key] = entry
    return entries


def validate_shape_files(path: Path) -> None:
    for line_number, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        fields = line.split()
        if len(fields) < 4 or fields[0] != "shapes":
            continue
        filename = fields[3]
        if filename in {"FAKE", "-"}:
            continue
        if "://" in filename or "$" in filename:
            raise ValidationError(
                f"{path}:{line_number}: non-local or templated shape path is not accepted: {filename}"
            )
        shape_path = Path(filename).expanduser()
        if not shape_path.is_absolute():
            shape_path = path.parent / shape_path
        if not shape_path.is_file():
            raise ValidationError(
                f"{path}:{line_number}: referenced shape file does not exist: {shape_path}"
            )


def parse_nuisances(path: Path) -> dict[str, str]:
    nuisances: dict[str, str] = {}
    text = path.read_text()
    required_markers = ("observation", "process", "rate")
    if any(not re.search(rf"(?m)^\s*{marker}\b", text) for marker in required_markers):
        raise ValidationError(f"{path}: card is missing observation/process/rate structure")
    if re.search(r"(?m)^\s*nuisance\s+edit\b", text):
        raise ValidationError(
            f"{path}: pre-existing nuisance edits are not supported; "
            "provide a normalized authoritative card"
        )
    validate_shape_files(path)
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        fields = line.split()
        if len(fields) < 2 or fields[1] not in NUISANCE_TYPES:
            continue
        name = fields[0].removesuffix("[nofloat]")
        nuisance_type = fields[1]
        previous = nuisances.get(name)
        if previous and previous != nuisance_type:
            raise ValidationError(
                f"{path}:{line_number}: nuisance {name!r} has conflicting types "
                f"{previous}/{nuisance_type}"
            )
        nuisances[name] = nuisance_type
    return nuisances


def rewrite_luminosity_nuisances(card_text: str, era: str, source: str = "card") -> str:
    """Replace legacy luminosity rows with the reviewed three-parameter split."""
    if era not in LUMINOSITY_SOURCE_ROWS:
        raise ValueError(f"unsupported luminosity era {era!r}")

    expected = LUMINOSITY_SOURCE_ROWS[era]
    found: dict[str, tuple[int, tuple[str, ...]]] = {}
    lines = card_text.splitlines()
    for index, raw in enumerate(lines):
        fields = raw.split("#", 1)[0].split()
        if len(fields) < 2:
            continue
        if fields[0].startswith("lumi") and fields[0] not in expected:
            raise ValidationError(
                f"{source}: unexpected luminosity nuisance {fields[0]!r}; "
                "refusing to risk double counting"
            )
        if fields[0] not in expected or fields[1] != "lnN":
            continue
        name = fields[0]
        if name in found:
            raise ValidationError(f"{source}: duplicate luminosity nuisance {name!r}")
        found[name] = (index, tuple(fields[2:]))

    missing = sorted(set(expected) - set(found))
    if missing:
        raise ValidationError(
            f"{source}: missing expected {era} luminosity nuisance(s): {', '.join(missing)}"
        )
    for name, expected_effects in expected.items():
        actual_effects = found[name][1]
        if actual_effects != expected_effects:
            raise ValidationError(
                f"{source}: {name} effects are {actual_effects}, expected {expected_effects}; "
                "refusing to apply the Twiki luminosity replacement"
            )

    first_index = min(index for index, _ in found.values())
    source_indices = {index for index, _ in found.values()}
    width = max(len(name) for name, _ in LUMINOSITY_REPLACEMENT_ROWS[era]) + 2
    replacement = [
        f"{name:<{width}} lnN  {'  '.join(effects)}"
        for name, effects in LUMINOSITY_REPLACEMENT_ROWS[era]
    ]
    output: list[str] = []
    for index, line in enumerate(lines):
        if index == first_index:
            output.extend(replacement)
        if index not in source_indices:
            output.append(line)
    return "\n".join(output) + ("\n" if card_text.endswith("\n") else "")


def discover_1718_cards(base: Path) -> dict[tuple[str, int], Path]:
    cards: dict[tuple[str, int], Path] = {}
    for channel in sorted(CHANNELS):
        directory = base / channel
        for card in sorted(directory.glob(f"combine_{channel}_*.txt")):
            match = re.fullmatch(rf"combine_{channel}_(\d+)\.txt", card.name)
            if match:
                cards[(channel, int(match.group(1)))] = card.resolve()
    if not cards:
        raise ValidationError(f"{base}: no combined_v5 2017+2018 cards found")
    return cards


def validate_coverage(
    manifest: dict[tuple[str, int], ManifestEntry],
    cards_1718: dict[tuple[str, int], Path],
    allow_mass_subset: bool = False,
) -> None:
    missing_2016 = sorted(set(cards_1718) - set(manifest))
    extra_2016 = sorted(set(manifest) - set(cards_1718))
    if (missing_2016 and not allow_mass_subset) or extra_2016:
        details = []
        if missing_2016 and not allow_mass_subset:
            details.append(f"missing 2016 cards: {missing_2016}")
        if extra_2016:
            details.append(f"2016 cards without a 2017+2018 match: {extra_2016}")
        raise ValidationError("mass-grid mismatch; " + "; ".join(details))


def build_nuisance_edits(
    channel: str,
    nuisances_2016: dict[str, str],
    nuisances_1718: dict[str, str],
    policy: dict[tuple[str, str, str], PolicyEntry],
) -> tuple[str, ...]:
    channel_policy = [entry for entry in policy.values() if entry.channel == channel]
    covered_sources = {entry.nuisance_2016 for entry in channel_policy}
    unclassified = sorted(set(nuisances_2016) - covered_sources)
    if unclassified:
        raise ValidationError(
            f"{channel}: 2016 nuisances lack an explicit policy: {', '.join(unclassified)}"
        )

    covered_collisions = {
        entry.nuisance_2016
        for entry in channel_policy
        if entry.nuisance_2016 == entry.nuisance_1718
    }
    collisions = set(nuisances_2016) & set(nuisances_1718)
    unexplained = sorted(collisions - covered_collisions)
    if unexplained:
        raise ValidationError(
            f"{channel}: same-name nuisances lack an explicit policy: {', '.join(unexplained)}"
        )

    edits: list[str] = []
    output_names = set(nuisances_1718)
    for entry in sorted(channel_policy, key=lambda item: (item.nuisance_2016, item.nuisance_1718)):
        if entry.nuisance_2016 not in nuisances_2016:
            raise ValidationError(f"{channel}: 2016 nuisance not found: {entry.nuisance_2016}")
        type_2016 = nuisances_2016[entry.nuisance_2016]
        if entry.relationship == "independent":
            if entry.nuisance_2016 in nuisances_1718:
                raise ValidationError(
                    f"{channel}: independent policy cannot leave same-name collision "
                    f"{entry.nuisance_2016!r} unresolved"
                )
            continue

        if entry.nuisance_1718 not in nuisances_1718:
            raise ValidationError(f"{channel}: 2017+2018 nuisance not found: {entry.nuisance_1718}")
        type_1718 = nuisances_1718[entry.nuisance_1718]
        if type_2016 != type_1718:
            raise ValidationError(
                f"{channel}: nuisance type mismatch for "
                f"{entry.nuisance_2016}/{entry.nuisance_1718}: {type_2016} vs {type_1718}"
            )

        if entry.relationship == "correlated":
            if entry.nuisance_2016 == entry.nuisance_1718:
                continue
            new_name = entry.nuisance_1718
        else:
            new_name = entry.output_name_2016
            if new_name in output_names or new_name in nuisances_2016:
                raise ValidationError(f"{channel}: output nuisance name already exists: {new_name}")
            output_names.add(new_name)

        if type_2016 not in SCOPED_RENAME_TYPES:
            raise ValidationError(
                f"{channel}: scoped rename of {type_2016} nuisance "
                f"{entry.nuisance_2016!r} is unsafe; rename it in the authoritative "
                "2016 statistical model and update its hash"
            )
        edits.append(f"nuisance edit rename * run2016.* {entry.nuisance_2016} {new_name}")
    return tuple(edits)


def audit_inputs(
    manifest: dict[tuple[str, int], ManifestEntry],
    cards_1718: dict[tuple[str, int], Path],
    policy: dict[tuple[str, str, str], PolicyEntry],
    allow_mass_subset: bool = False,
) -> dict[tuple[str, int], tuple[str, ...]]:
    validate_coverage(manifest, cards_1718, allow_mass_subset=allow_mass_subset)
    edits: dict[tuple[str, int], tuple[str, ...]] = {}
    for key in sorted(manifest):
        entry = manifest[key]
        nuisances_2016 = parse_nuisances(entry.card_path)
        nuisances_1718 = parse_nuisances(cards_1718[key])
        rewrite_luminosity_nuisances(
            entry.card_path.read_text(), "2016", str(entry.card_path)
        )
        rewrite_luminosity_nuisances(
            cards_1718[key].read_text(), "1718", str(cards_1718[key])
        )
        nuisances_2016 = {
            name: kind
            for name, kind in nuisances_2016.items()
            if name not in LUMINOSITY_SOURCE_ROWS["2016"]
        }
        nuisances_1718 = {
            name: kind
            for name, kind in nuisances_1718.items()
            if name not in LUMINOSITY_SOURCE_ROWS["1718"]
        }
        edits[key] = build_nuisance_edits(entry.channel, nuisances_2016, nuisances_1718, policy)
    return edits


def _replace_kmax_with_wildcard(card_text: str) -> str:
    updated, count = re.subn(r"(?m)^(\s*kmax)\s+\S+", r"\1 *", card_text, count=1)
    if count != 1:
        raise ValidationError("combineCards.py output has no kmax declaration")
    return updated


def prepare_cards(
    manifest: dict[tuple[str, int], ManifestEntry],
    cards_1718: dict[tuple[str, int], Path],
    edits: dict[tuple[str, int], tuple[str, ...]],
    output_dir: Path,
    combine_cards: str,
    manifest_path: Path,
    policy_path: Path,
    mass_grid_mode: str,
    provisional_workflow_test: bool = False,
) -> list[PreparedCard]:
    if output_dir.exists():
        raise ValidationError(f"output directory already exists: {output_dir}")
    if not shutil.which(combine_cards):
        raise ValidationError(f"combineCards.py command not found: {combine_cards}")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}.", dir=output_dir.parent))
    prepared: list[PreparedCard] = []
    try:
        normalized_dir = staging / "normalized_inputs"
        for key in sorted(manifest):
            channel, mass = key
            entry = manifest[key]
            target_dir = staging / channel
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / f"combine_{channel}_{mass}.txt"
            normalized_channel = normalized_dir / channel
            normalized_channel.mkdir(parents=True, exist_ok=True)
            normalized_2016 = normalized_channel / f"run2016_{channel}_{mass}.txt"
            normalized_1718 = normalized_channel / f"run1718_{channel}_{mass}.txt"
            normalized_2016.write_text(
                _replace_kmax_with_wildcard(
                    rewrite_luminosity_nuisances(
                        entry.card_path.read_text(), "2016", str(entry.card_path)
                    )
                )
            )
            normalized_1718.write_text(
                _replace_kmax_with_wildcard(
                    rewrite_luminosity_nuisances(
                        cards_1718[key].read_text(), "1718", str(cards_1718[key])
                    )
                )
            )
            command = [
                combine_cards,
                "-S",
                f"run2016={normalized_2016}",
                f"run1718={normalized_1718}",
            ]
            result = subprocess.run(command, text=True, capture_output=True, check=False)
            if result.returncode != 0:
                raise ValidationError(
                    f"combineCards.py failed for {channel} M={mass}:\n{result.stderr.strip()}"
                )
            text = _replace_kmax_with_wildcard(result.stdout).rstrip() + "\n"
            if provisional_workflow_test:
                text = (
                    "# PROVISIONAL FULL RUN 2 WORKFLOW TEST - NOT FOR PHYSICS USE\n"
                    "# The recovered 2016 nuisance model is not yet authoritative.\n"
                    + text
                )
            if edits[key]:
                text += "\n# Explicit Full Run 2 correlation policy\n"
                text += "\n".join(edits[key]) + "\n"
            target.write_text(text)
            prepared.append(
                PreparedCard(
                    channel=channel,
                    mass_GeV=mass,
                    card_2016=str(entry.card_path),
                    card_1718=str(cards_1718[key]),
                    output_card=str(Path(channel) / target.name),
                    nuisance_edits=edits[key],
                )
            )

        metadata = {
            "status": (
                "provisional_workflow_test_cards_prepared_not_limits_run"
                if provisional_workflow_test
                else "cards_prepared_not_limits_run"
            ),
            "physics_use": "forbidden" if provisional_workflow_test else "requires_validation",
            "provisional_workflow_test": provisional_workflow_test,
            "manifest": str(manifest_path.resolve()),
            "manifest_sha256": file_sha256(manifest_path),
            "correlation_policy": str(policy_path.resolve()),
            "correlation_policy_sha256": file_sha256(policy_path),
            "combine_cards_command": combine_cards,
            "mass_grid_mode": mass_grid_mode,
            "luminosity_policy": {
                "name": LUMINOSITY_POLICY_NAME,
                "source": LUMINOSITY_POLICY_SOURCE,
                "source_rows_replaced": LUMINOSITY_SOURCE_ROWS,
                "replacement_rows": {
                    era: {name: effects for name, effects in rows}
                    for era, rows in LUMINOSITY_REPLACEMENT_ROWS.items()
                },
            },
            "cards": [asdict(card) for card in prepared],
        }
        (staging / "PREPARATION_METADATA.json").write_text(
            json.dumps(metadata, indent=2, sort_keys=True) + "\n"
        )
        staging.rename(output_dir)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return prepared


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path, help="validated 2016 card manifest TSV")
    parser.add_argument("--correlations", required=True, type=Path, help="explicit nuisance policy TSV")
    parser.add_argument(
        "--cards-1718-base",
        type=Path,
        default=Path("limit/AN260710_limit_20260710/combined_v5"),
        help="base directory containing eeg/ and mmg/ combined v5 cards",
    )
    parser.add_argument("--output-dir", type=Path, help="new directory for prepared Full Run 2 cards")
    parser.add_argument("--combine-cards", default="combineCards.py", help="combineCards.py executable")
    parser.add_argument("--expected-2016-lumi", type=float, default=35.9)
    parser.add_argument("--lumi-tolerance", type=float, default=0.05)
    parser.add_argument(
        "--audit-only",
        action="store_true",
        help="validate all inputs and policies without creating combined cards",
    )
    parser.add_argument(
        "--allow-mass-subset",
        action="store_true",
        help="explicitly allow the validated 2016 grid to be a subset of the v5 grid",
    )
    parser.add_argument(
        "--allow-provisional-workflow-test",
        action="store_true",
        help=(
            "accept only verification_status=provisional inputs and stamp every output "
            "as a non-physics workflow test; the output directory name must contain "
            "'workflow_test'"
        ),
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        required_status = "provisional" if args.allow_provisional_workflow_test else "validated"
        manifest = load_manifest(
            args.manifest,
            args.expected_2016_lumi,
            args.lumi_tolerance,
            required_status=required_status,
        )
        policy = load_policy(args.correlations)
        cards_1718 = discover_1718_cards(args.cards_1718_base)
        edits = audit_inputs(
            manifest,
            cards_1718,
            policy,
            allow_mass_subset=args.allow_mass_subset,
        )
        input_label = "provisional workflow-test" if args.allow_provisional_workflow_test else "authoritative"
        coverage = "the complete" if len(manifest) == len(cards_1718) else "a subset of the"
        print(
            f"Audit passed: {len(manifest)} {input_label} 2016 cards cover {coverage} "
            f"{len(cards_1718)}-card 2017+2018 v5 grid."
        )
        if args.audit_only:
            print("No output was created (--audit-only).")
            return 0
        if args.output_dir is None:
            raise ValidationError("--output-dir is required unless --audit-only is used")
        if (
            args.allow_provisional_workflow_test
            and "workflow_test" not in args.output_dir.name.lower()
        ):
            raise ValidationError(
                "provisional output directory name must contain 'workflow_test'"
            )
        prepared = prepare_cards(
            manifest,
            cards_1718,
            edits,
            args.output_dir,
            args.combine_cards,
            args.manifest,
            args.correlations,
            (
                "provisional_2016_subset_workflow_test"
                if args.allow_provisional_workflow_test and args.allow_mass_subset
                else "provisional_exact_v5_grid_workflow_test"
                if args.allow_provisional_workflow_test
                else "validated_2016_subset"
                if args.allow_mass_subset
                else "exact_v5_grid"
            ),
            provisional_workflow_test=args.allow_provisional_workflow_test,
        )
        print(f"Prepared {len(prepared)} cards under {args.output_dir}.")
        print("No text2workspace, limits, or compositeness-scale conversion was run.")
        return 0
    except (OSError, ValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
