#!/usr/bin/env python3
"""Extract the recovered multi-Lambda theory grid from the legacy XLSX file.

The workbook is parsed with the Python standard library so the extraction does
not depend on Excel, LibreOffice, or openpyxl.  The workbook's cached
``average[fb]`` cells are retained verbatim to reproduce the legacy input.  A
mass-dependent retained NLO k-factor is then applied exactly once.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import math
import re
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Iterable, Sequence
from xml.etree import ElementTree as ET


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(REPO_DIR))

SOURCE_SHEET = "Compositeness scale_230626"
EXPECTED_SOURCE_SHA256 = (
    "17ee03aa5f1f7cd1c6c74c37ebb626d4629f02f48c5bbc1f5b5f248c5ed821aa"
)
EXPECTED_MASSES_GEV = (250, 500, 750, 1000, 1250, 1500, 1750, 2000, 3000, 4000, 5000)
EXPECTED_ROW_COUNT = 149
EXPECTED_VALID_ROW_COUNT = 142
SOURCE_GRID_FIRST_ROW = 2
SOURCE_GRID_LAST_ROW = 44
WORKSHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


class ValidationError(RuntimeError):
    """Raised when the workbook cannot reproduce the audited theory grid."""


@dataclass(frozen=True)
class Cell:
    value: str | None
    cell_type: str | None


@dataclass(frozen=True)
class RawPoint:
    mass_GeV: int
    lambda_GeV: int
    sigma_LO_fb: float
    sigma_LO_pb: float
    source_log_count: int
    source_text_numeric_log_count: int
    recomputed_log_average_fb: float | None
    average_relative_difference: float | None
    average_check: str
    source_average_cell: str


@dataclass(frozen=True)
class OutputPoint:
    raw: RawPoint
    kfactor: float
    sigma_times_B_fb: float


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def column_name(number: int) -> str:
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def column_number(reference: str) -> int:
    match = re.match(r"[A-Z]+", reference)
    if not match:
        raise ValidationError(f"invalid cell reference: {reference}")
    result = 0
    for character in match.group():
        result = result * 26 + ord(character) - 64
    return result


def numeric(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(value.replace("\xa0", "").strip())
    except ValueError:
        return None


def _shared_strings(archive: zipfile.ZipFile) -> list[str]:
    namespace = {"x": WORKSHEET_NS}
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    return [
        "".join(node.text or "" for node in item.iter(f"{{{WORKSHEET_NS}}}t"))
        for item in root.findall("x:si", namespace)
    ]


def _worksheet_path(archive: zipfile.ZipFile, sheet_name: str) -> str:
    namespace = {"x": WORKSHEET_NS, "r": REL_NS}
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    relationship_id = None
    for sheet in workbook.findall("x:sheets/x:sheet", namespace):
        if sheet.get("name") == sheet_name:
            relationship_id = sheet.get(f"{{{REL_NS}}}id")
            break
    if not relationship_id:
        raise ValidationError(f"workbook has no sheet named {sheet_name!r}")

    relationships = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    for relation in relationships.findall(f"{{{PACKAGE_REL_NS}}}Relationship"):
        if relation.get("Id") == relationship_id:
            target = relation.get("Target")
            if not target:
                break
            return "xl/" + target.lstrip("/")
    raise ValidationError(f"cannot resolve worksheet relationship {relationship_id}")


def load_cells(path: Path, sheet_name: str = SOURCE_SHEET) -> dict[str, Cell]:
    namespace = {"x": WORKSHEET_NS}
    with zipfile.ZipFile(path) as archive:
        strings = _shared_strings(archive)
        worksheet = ET.fromstring(archive.read(_worksheet_path(archive, sheet_name)))

    cells: dict[str, Cell] = {}
    for element in worksheet.findall(".//x:c", namespace):
        reference = element.get("r")
        if not reference:
            continue
        value_element = element.find("x:v", namespace)
        raw = value_element.text if value_element is not None else None
        cell_type = element.get("t")
        if cell_type == "s" and raw is not None:
            value = strings[int(raw)]
        elif cell_type == "inlineStr":
            value = "".join(
                node.text or "" for node in element.iter(f"{{{WORKSHEET_NS}}}t")
            )
        else:
            value = raw
        cells[reference] = Cell(value=value, cell_type=cell_type)
    return cells


def _cell(cells: dict[str, Cell], column: int, row: int) -> Cell:
    return cells.get(f"{column_name(column)}{row}", Cell(None, None))


def discover_blocks(cells: dict[str, Cell]) -> list[int]:
    if not cells:
        raise ValidationError("worksheet has no cells")
    last_column = max(column_number(reference) for reference in cells)
    blocks = []
    for first_column in range(1, last_column + 1):
        headers = (
            _cell(cells, first_column, 1).value,
            _cell(cells, first_column + 1, 1).value,
            _cell(cells, first_column + 8, 1).value,
            _cell(cells, first_column + 9, 1).value,
        )
        if headers == ("m_e*", "LAMBDA", "average[fb]", "average[pb]"):
            blocks.append(first_column)
    if not blocks:
        raise ValidationError("no legacy theory-grid blocks found")
    return blocks


def extract_raw_points(cells: dict[str, Cell]) -> list[RawPoint]:
    points: list[RawPoint] = []
    for first_column in discover_blocks(cells):
        block_points = []
        for row in range(SOURCE_GRID_FIRST_ROW, SOURCE_GRID_LAST_ROW + 1):
            mass = numeric(_cell(cells, first_column, row).value)
            lambda_gev = numeric(_cell(cells, first_column + 1, row).value)
            average_fb = numeric(_cell(cells, first_column + 8, row).value)
            average_pb = numeric(_cell(cells, first_column + 9, row).value)
            if None in (mass, lambda_gev, average_fb, average_pb):
                continue
            if not all(float(value).is_integer() for value in (mass, lambda_gev)):
                raise ValidationError(
                    f"non-integer mass/Lambda at {column_name(first_column)}{row}"
                )
            logs = []
            text_numeric_count = 0
            for column in range(first_column + 3, first_column + 8):
                log_cell = _cell(cells, column, row)
                log_value = numeric(log_cell.value)
                if log_value is None:
                    continue
                logs.append(log_value)
                if log_cell.cell_type == "s":
                    text_numeric_count += 1

            recomputed = mean(logs) * 1000.0 if logs else None
            relative_difference = (
                abs(recomputed - average_fb) / average_fb if recomputed is not None else None
            )
            if recomputed is None:
                average_check = "no_log_inputs_cached_average"
            elif math.isclose(recomputed, average_fb, rel_tol=1e-10, abs_tol=1e-12):
                average_check = "matches_all_numeric_logs"
            elif text_numeric_count:
                average_check = "cached_excel_average_excludes_text_numeric_log"
            else:
                raise ValidationError(
                    f"{column_name(first_column + 8)}{row}: cached average {average_fb} "
                    f"does not match numeric logs {recomputed}"
                )
            if not math.isclose(average_pb, average_fb / 1000.0, rel_tol=1e-12):
                raise ValidationError(
                    f"{column_name(first_column + 9)}{row}: pb/fb conversion mismatch"
                )
            block_points.append(
                RawPoint(
                    mass_GeV=int(mass),
                    lambda_GeV=int(lambda_gev),
                    sigma_LO_fb=average_fb,
                    sigma_LO_pb=average_pb,
                    source_log_count=len(logs),
                    source_text_numeric_log_count=text_numeric_count,
                    recomputed_log_average_fb=recomputed,
                    average_relative_difference=relative_difference,
                    average_check=average_check,
                    source_average_cell=f"{column_name(first_column + 8)}{row}",
                )
            )
        if block_points:
            masses = {point.mass_GeV for point in block_points}
            if len(masses) != 1:
                raise ValidationError(
                    f"block {column_name(first_column)} has multiple masses: {sorted(masses)}"
                )
            points.extend(block_points)
    return sorted(points, key=lambda point: (point.mass_GeV, point.lambda_GeV))


def validate_raw_points(points: Sequence[RawPoint]) -> None:
    if len(points) != EXPECTED_ROW_COUNT:
        raise ValidationError(
            f"expected {EXPECTED_ROW_COUNT} grid rows, found {len(points)}"
        )
    masses = tuple(sorted({point.mass_GeV for point in points}))
    if masses != EXPECTED_MASSES_GEV:
        raise ValidationError(f"unexpected mass grid: {masses}")
    keys = {(point.mass_GeV, point.lambda_GeV) for point in points}
    if len(keys) != len(points):
        raise ValidationError("duplicate mass/Lambda keys in extracted grid")
    if any(
        not math.isfinite(value) or value <= 0
        for point in points
        for value in (point.sigma_LO_fb, point.sigma_LO_pb)
    ):
        raise ValidationError("non-positive or non-finite cross section in grid")
    valid_count = sum(point.lambda_GeV >= point.mass_GeV for point in points)
    if valid_count != EXPECTED_VALID_ROW_COUNT:
        raise ValidationError(
            f"expected {EXPECTED_VALID_ROW_COUNT} Lambda>=M* rows, found {valid_count}"
        )
    for mass in masses:
        selected = [point for point in points if point.mass_GeV == mass]
        for left, right in zip(selected, selected[1:]):
            if not left.lambda_GeV < right.lambda_GeV:
                raise ValidationError(f"mass {mass}: Lambda values are not strictly ordered")
            if not left.sigma_LO_fb > right.sigma_LO_fb:
                raise ValidationError(
                    f"mass {mass}: cross section does not decrease with Lambda"
                )


def apply_kfactors(points: Sequence[RawPoint]) -> list[OutputPoint]:
    from utils.datacard_builder import KFACTOR_BY_MASS

    output = []
    for point in points:
        try:
            kfactor = float(KFACTOR_BY_MASS[point.mass_GeV])
        except KeyError as exc:
            raise ValidationError(
                f"no retained k-factor for mass {point.mass_GeV} GeV"
            ) from exc
        output.append(
            OutputPoint(
                raw=point,
                kfactor=kfactor,
                sigma_times_B_fb=point.sigma_LO_fb * kfactor,
            )
        )
    return output


def _legacy_curve_lambda(curve: str, mass: int) -> int | None:
    if curve == "LambdaEqMass":
        return mass
    match = re.fullmatch(r"Lambda(\d+(?:p\d+)?)", curve)
    if not match:
        return None
    return int(float(match.group(1).replace("p", ".")) * 1000)


def compare_legacy_anchors(
    points: Sequence[OutputPoint], legacy_table: Path
) -> tuple[int, float]:
    extracted = {
        (point.raw.mass_GeV, point.raw.lambda_GeV): point.sigma_times_B_fb
        for point in points
    }
    comparisons = []
    with legacy_table.open() as handle:
        rows = [line.split() for line in handle if line.strip() and not line.startswith("#")]
    header = rows[0]
    for fields in rows[1:]:
        row = dict(zip(header, fields))
        mass = int(row["mass_GeV"])
        lambda_gev = _legacy_curve_lambda(row["curve"], mass)
        if lambda_gev is None or (mass, lambda_gev) not in extracted:
            continue
        legacy = float(row["sigma_times_B_fb"])
        relative = abs(extracted[(mass, lambda_gev)] - legacy) / legacy
        comparisons.append(relative)
    if len(comparisons) < 20:
        raise ValidationError(
            f"expected at least 20 shared legacy anchors, found {len(comparisons)}"
        )
    maximum = max(comparisons)
    if maximum > 0.05:
        raise ValidationError(
            f"legacy anchor disagreement exceeds 5%: maximum relative difference {maximum:.4%}"
        )
    return len(comparisons), maximum


def render_csv(
    points: Sequence[OutputPoint], source_path: Path, source_digest: str
) -> str:
    output = io.StringIO()
    output.write(f"# Source workbook: {source_path.name}\n")
    output.write(f"# Source sheet: {SOURCE_SHEET}\n")
    output.write(f"# Source SHA-256: {source_digest}\n")
    output.write(
        "# sigma_times_B_fb = cached workbook average[fb] * retained mass-dependent NLO k-factor\n"
    )
    output.write(
        "# The cached workbook average is preserved; average_check flags numeric-looking text logs excluded by Excel AVERAGE.\n"
    )
    output.write(
        "# Coverage is the recovered 11-mass grid only; missing masses are not interpolated or extrapolated.\n"
    )
    fieldnames = (
        "mass_GeV",
        "Lambda_TeV",
        "sigma_LO_fb",
        "kfactor",
        "sigma_times_B_fb",
        "valid_Lambda_ge_Mstar",
        "source_log_count",
        "source_text_numeric_log_count",
        "recomputed_log_average_fb",
        "average_relative_difference",
        "average_check",
        "source_average_cell",
    )
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for point in points:
        raw = point.raw
        writer.writerow(
            {
                "mass_GeV": raw.mass_GeV,
                "Lambda_TeV": f"{raw.lambda_GeV / 1000.0:.12g}",
                "sigma_LO_fb": f"{raw.sigma_LO_fb:.12g}",
                "kfactor": f"{point.kfactor:.12g}",
                "sigma_times_B_fb": f"{point.sigma_times_B_fb:.12g}",
                "valid_Lambda_ge_Mstar": "yes" if raw.lambda_GeV >= raw.mass_GeV else "no",
                "source_log_count": raw.source_log_count,
                "source_text_numeric_log_count": raw.source_text_numeric_log_count,
                "recomputed_log_average_fb": (
                    "" if raw.recomputed_log_average_fb is None else f"{raw.recomputed_log_average_fb:.12g}"
                ),
                "average_relative_difference": (
                    "" if raw.average_relative_difference is None else f"{raw.average_relative_difference:.12g}"
                ),
                "average_check": raw.average_check,
                "source_average_cell": raw.source_average_cell,
            }
        )
    return output.getvalue()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=REPO_DIR / "Cross-section_230626.xlsx",
        help="Recovered legacy workbook",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=SCRIPT_DIR / "theory_grid_compositeness_230626_nlo.csv",
    )
    parser.add_argument(
        "--legacy-anchor-table",
        type=Path,
        default=SCRIPT_DIR / "theory_curves_compositeness_scales.tsv",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite the output CSV")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate that the existing output exactly matches a fresh extraction",
    )
    parser.add_argument(
        "--allow-source-hash-mismatch",
        action="store_true",
        help="Allow an intentional source-workbook revision after manual review",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        source_digest = sha256(args.input)
        if source_digest != EXPECTED_SOURCE_SHA256 and not args.allow_source_hash_mismatch:
            raise ValidationError(
                "source workbook SHA-256 changed; review the workbook before extracting: "
                f"expected {EXPECTED_SOURCE_SHA256}, got {source_digest}"
            )
        raw_points = extract_raw_points(load_cells(args.input))
        validate_raw_points(raw_points)
        points = apply_kfactors(raw_points)
        anchor_count, anchor_maximum = compare_legacy_anchors(
            points, args.legacy_anchor_table
        )
        rendered = render_csv(points, args.input, source_digest)
        if args.check:
            if not args.output.is_file():
                raise ValidationError(f"output does not exist: {args.output}")
            if args.output.read_text() != rendered:
                raise ValidationError(f"output is stale: {args.output}")
            action = "Validated"
        else:
            if args.output.exists() and not args.force:
                raise ValidationError(
                    f"refusing to overwrite {args.output}; pass --force after review"
                )
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered)
            action = "Wrote"

        flagged = sum(
            point.raw.average_check
            == "cached_excel_average_excludes_text_numeric_log"
            for point in points
        )
        invalid_region = sum(
            point.raw.lambda_GeV < point.raw.mass_GeV for point in points
        )
        print(f"{action} {args.output}")
        print(
            f"Rows={len(points)}, masses={len(EXPECTED_MASSES_GEV)}, "
            f"text-log audit flags={flagged}, Lambda<M* rows={invalid_region}"
        )
        print(
            f"Legacy anchor checks={anchor_count}, "
            f"maximum relative difference={anchor_maximum:.4%}"
        )
        return 0
    except (OSError, ValueError, zipfile.BadZipFile, ValidationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
