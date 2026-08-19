#!/usr/bin/env python3
"""Build controlled legacy-to-v4 expected-limit decomposition cards."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


CASES = {
    "ll": "legacy signal + legacy nuisances",
    "fl": "final signal + legacy nuisances",
    "fs": "final signal + v4 scale/resolution nuisances",
    "fv": "final signal + full v4 nuisances",
}
CHANNEL_TAGS = {"eeg": "e", "mmg": "m"}
NUISANCE_TYPES = {"lnN", "param", "flatParam", "discrete"}
SHAPE_NUISANCE_PREFIXES = ("egm_scale_", "egm_res_", "muo_scale_", "muo_res_")


class ValidationError(RuntimeError):
    pass


def parse_masses(value: str) -> tuple[int, ...]:
    masses = tuple(int(item.strip()) for item in value.split(",") if item.strip())
    if not masses or any(mass <= 0 for mass in masses) or len(set(masses)) != len(masses):
        raise argparse.ArgumentTypeError("masses must be unique positive integers")
    return masses


def nuisance_lines(text: str) -> list[str]:
    selected = []
    for line in text.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] in NUISANCE_TYPES:
            selected.append(" ".join(fields))
    return selected


def rate_values(text: str) -> tuple[str, ...]:
    rows = [line.split()[1:] for line in text.splitlines() if line.split()[:1] == ["rate"]]
    if len(rows) != 1:
        raise ValidationError(f"expected one rate row, found {len(rows)}")
    return tuple(rows[0])


def shape_nuisances_from_v4(text: str) -> list[str]:
    return [
        line
        for line in nuisance_lines(text)
        if line.split()[0].startswith(SHAPE_NUISANCE_PREFIXES)
    ]


def replace_kmax(text: str) -> str:
    output = []
    found = False
    for line in text.splitlines():
        fields = line.split()
        if fields[:1] == ["kmax"]:
            suffix = " " + " ".join(fields[2:]) if len(fields) > 2 else ""
            output.append(f"kmax *{suffix}")
            found = True
        else:
            output.append(line)
    if not found:
        raise ValidationError("card has no kmax declaration")
    return "\n".join(output) + "\n"


def rewrite_shapes(
    text: str,
    *,
    channel: str,
    mass: int,
    legacy_workspace_base: Path,
    final_workspace_base: Path,
    final_signal: bool,
) -> str:
    tag = CHANNEL_TAGS[channel]
    output = []
    seen = set()
    for line in text.splitlines():
        fields = line.split()
        if len(fields) >= 5 and fields[0] == "shapes" and fields[1] in {
            "signal",
            "background",
            "data_obs",
        }:
            process, bin_name = fields[1], fields[2]
            if bin_name not in {"y2017", "y2018"}:
                raise ValidationError(f"unexpected combined-card bin: {bin_name}")
            year = bin_name[1:]
            short_year = year[2:]
            workspace_name = f"workspace{short_year}{tag}{mass}.root"
            base = legacy_workspace_base / f"{year}{tag}"
            if process == "signal" and final_signal:
                base = final_workspace_base / f"{year}{tag}"
            workspace = (base / workspace_name).resolve()
            if not workspace.is_file():
                raise ValidationError(f"missing {process} workspace: {workspace}")
            object_name = {
                "signal": "signal",
                "background": "roomultipdf",
                "data_obs": "data",
            }[process]
            output.append(
                f"shapes {process:<10} {bin_name:<12} {workspace} workspace:{object_name}"
            )
            seen.add((process, bin_name))
        else:
            output.append(line)
    expected = {
        (process, bin_name)
        for process in ("signal", "background", "data_obs")
        for bin_name in ("y2017", "y2018")
    }
    if seen != expected:
        raise ValidationError(f"shape declaration mismatch: found {sorted(seen)}")
    return "\n".join(output) + "\n"


def replace_scale_resolution_nuisances(legacy_text: str, v4_text: str) -> str:
    additions = shape_nuisances_from_v4(v4_text)
    if not additions:
        raise ValidationError("v4 card has no scale/resolution nuisances")

    output = []
    inserted = False
    for line in legacy_text.splitlines():
        fields = line.split()
        if fields and fields[0].startswith("eg_scale_"):
            continue
        if not inserted and fields[:1] == ["lumi_cor1718"]:
            output.extend(additions)
            inserted = True
        output.append(line)
    if not inserted:
        raise ValidationError("legacy card has no lumi_cor1718 insertion point")
    return "\n".join(output) + "\n"


def add_provenance(text: str, case_name: str) -> str:
    return (
        f"# legacy-v4 A/B case {case_name}: {CASES[case_name]}\n"
        "# background, data, rates, background sharing, and runtime are held fixed\n"
        + text
    )


def build_card(
    case_name: str,
    legacy_text: str,
    v4_text: str,
    *,
    channel: str,
    mass: int,
    legacy_workspace_base: Path,
    final_workspace_base: Path,
) -> str:
    if case_name == "fv":
        text = v4_text
    else:
        text = legacy_text
        if case_name == "fs":
            text = replace_scale_resolution_nuisances(text, v4_text)

    text = replace_kmax(text)
    text = rewrite_shapes(
        text,
        channel=channel,
        mass=mass,
        legacy_workspace_base=legacy_workspace_base,
        final_workspace_base=final_workspace_base,
        final_signal=case_name != "ll",
    )
    return add_provenance(text, case_name)


def validate_cards(cards: dict[str, str], v4_text: str) -> None:
    rates = {case_name: rate_values(text) for case_name, text in cards.items()}
    if len(set(rates.values())) != 1:
        raise ValidationError(f"rates differ across cases: {rates}")

    ll_nuisances = nuisance_lines(cards["ll"])
    if nuisance_lines(cards["fl"]) != ll_nuisances:
        raise ValidationError("ll and fl must differ only in the signal workspace")

    background_names = {
        case_name: [
            line
            for line in nuisance_lines(text)
            if line.split()[1] in {"flatParam", "discrete"}
        ]
        for case_name, text in cards.items()
    }
    if len({tuple(value) for value in background_names.values()}) != 1:
        raise ValidationError(f"background declarations differ: {background_names}")

    expected_v4_nuisances = nuisance_lines(replace_kmax(v4_text))
    if nuisance_lines(cards["fv"]) != expected_v4_nuisances:
        raise ValidationError("fv nuisance model does not match the v4 card")

    expected_shape = set(shape_nuisances_from_v4(v4_text))
    actual_shape = {
        line
        for line in nuisance_lines(cards["fs"])
        if line.split()[0].startswith(SHAPE_NUISANCE_PREFIXES)
    }
    if actual_shape != expected_shape:
        raise ValidationError("fs scale/resolution nuisances do not match v4")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    script_dir = Path(__file__).resolve().parent
    production = script_dir / "AN260710_limit_20260710"
    parser.add_argument(
        "--legacy-card-base",
        type=Path,
        default=Path(
            "/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/"
            "230621_limit_updates/Combine1718"
        ),
    )
    parser.add_argument(
        "--legacy-workspace-base",
        type=Path,
        default=Path(
            "/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/"
            "230621_limit_updates"
        ),
    )
    parser.add_argument("--v4-combined-base", type=Path, default=production / "combined_v4")
    parser.add_argument(
        "--final-workspace-base", type=Path, default=production / "shape_workspaces_v4"
    )
    parser.add_argument("--output-base", type=Path, default=production / "legacy_v4_ab" / "cards")
    parser.add_argument("--masses", type=parse_masses, default=(250, 500))
    args = parser.parse_args()

    manifest_rows = []
    for channel, tag in CHANNEL_TAGS.items():
        legacy_dir = args.legacy_card_base / f"230726_{channel}_250_9000"
        for mass in args.masses:
            legacy_card = legacy_dir / f"combine_{channel}_{mass}.txt"
            v4_card = args.v4_combined_base / channel / f"combine_{channel}_{mass}.txt"
            if not legacy_card.is_file() or not v4_card.is_file():
                raise ValidationError(f"missing input card: {legacy_card} or {v4_card}")
            legacy_text = legacy_card.read_text()
            v4_text = v4_card.read_text()
            cards = {
                case_name: build_card(
                    case_name,
                    legacy_text,
                    v4_text,
                    channel=channel,
                    mass=mass,
                    legacy_workspace_base=args.legacy_workspace_base,
                    final_workspace_base=args.final_workspace_base,
                )
                for case_name in CASES
            }
            validate_cards(cards, v4_text)
            for case_name, text in cards.items():
                output = args.output_base / case_name / channel / f"combine_{channel}_{mass}.txt"
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(text)
                manifest_rows.append(
                    {
                        "case": case_name,
                        "channel": channel,
                        "mass_GeV": mass,
                        "signal": "legacy" if case_name == "ll" else "final",
                        "nuisances": CASES[case_name].split(" + ", 1)[1],
                        "background": "legacy_shared",
                        "card": str(output.resolve()),
                    }
                )

    manifest = args.output_base.parent / "card_manifest.tsv"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=manifest_rows[0].keys(), delimiter="\t")
        writer.writeheader()
        writer.writerows(manifest_rows)
    print(f"Wrote {len(manifest_rows)} validated cards under {args.output_base}")
    print(f"Manifest: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
