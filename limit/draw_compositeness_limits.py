#!/usr/bin/env python3
"""Convert expected cross-section limits into compositeness-scale limits.

The default ``grid`` conversion is deliberately strict: theory points must
bracket every expected quantile and extrapolation is never performed.  The
explicit ``legacy-power`` mode reproduces the mass-specific power-law inverse
formulas used by the recovered 2023 workbook.  It records every extrapolated
quantile and remains a diagnostic legacy reproduction rather than a new
theory calculation.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence


LIMIT_COLUMNS = (
    "exp_m2s",
    "exp_m1s",
    "exp_median",
    "exp_p1s",
    "exp_p2s",
)
LAMBDA_COLUMNS = tuple(f"lambda_{name[4:]}_TeV" for name in LIMIT_COLUMNS)
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_LEGACY_POWER_FITS = SCRIPT_DIR / "legacy_compositeness_power_fits_230626.csv"
DEFAULT_LEGACY_MANUAL_POINTS = (
    SCRIPT_DIR / "legacy_compositeness_manual_points_230719.csv"
)


class ValidationError(ValueError):
    """Raised when an input cannot support a defensible conversion."""


@dataclass(frozen=True)
class LimitRow:
    mass_GeV: float
    exp_m2s: float
    exp_m1s: float
    exp_median: float
    exp_p1s: float
    exp_p2s: float

    def values(self) -> tuple[float, ...]:
        return tuple(getattr(self, name) for name in LIMIT_COLUMNS)


@dataclass(frozen=True)
class TheoryPoint:
    mass_GeV: float
    lambda_TeV: float
    sigma_times_B_fb: float
    source_label: str


@dataclass(frozen=True)
class LegacyPowerFit:
    mass_GeV: float
    coefficient_GeV: float
    exponent: float
    sigma_fit_min_fb: float
    sigma_fit_max_fb: float
    fit_point_count: int
    source_formula: str
    source_label: str


@dataclass(frozen=True)
class LegacyManualPoint:
    channel: str
    mass_GeV: float
    limit_source_mass_GeV: float
    lambda_m2s_TeV: float
    lambda_m1s_TeV: float
    lambda_median_TeV: float
    lambda_p1s_TeV: float
    lambda_p2s_TeV: float
    source_label: str

    def lambda_values(self) -> tuple[float, ...]:
        return (
            self.lambda_m2s_TeV,
            self.lambda_m1s_TeV,
            self.lambda_median_TeV,
            self.lambda_p1s_TeV,
            self.lambda_p2s_TeV,
        )


@dataclass(frozen=True)
class ConvertedRow:
    mass_GeV: float
    exp_m2s_fb: float
    exp_m1s_fb: float
    exp_median_fb: float
    exp_p1s_fb: float
    exp_p2s_fb: float
    lambda_m2s_TeV: float
    lambda_m1s_TeV: float
    lambda_median_TeV: float
    lambda_p1s_TeV: float
    lambda_p2s_TeV: float
    theory_lambda_min_TeV: float | None
    theory_lambda_max_TeV: float | None
    theory_sigma_max_fb: float | None
    theory_sigma_min_fb: float | None
    lambda_median_below_mstar: bool
    lambda_band_enters_below_mstar: bool
    conversion_method: str
    lambda_m2s_extrapolated: bool
    lambda_m1s_extrapolated: bool
    lambda_median_extrapolated: bool
    lambda_p1s_extrapolated: bool
    lambda_p2s_extrapolated: bool
    limit_source_mass_GeV: float
    legacy_manual_point: bool

    def lambda_values(self) -> tuple[float, ...]:
        return (
            self.lambda_m2s_TeV,
            self.lambda_m1s_TeV,
            self.lambda_median_TeV,
            self.lambda_p1s_TeV,
            self.lambda_p2s_TeV,
        )

    def extrapolated_values(self) -> tuple[bool, ...]:
        return (
            self.lambda_m2s_extrapolated,
            self.lambda_m1s_extrapolated,
            self.lambda_median_extrapolated,
            self.lambda_p1s_extrapolated,
            self.lambda_p2s_extrapolated,
        )


def finite_positive(value: str, *, context: str) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{context}: expected a number, got {value!r}") from exc
    if not math.isfinite(parsed) or parsed <= 0:
        raise ValidationError(f"{context}: expected a finite positive value, got {parsed}")
    return parsed


def _noncomment_lines(path: Path) -> list[tuple[int, str]]:
    lines = []
    with path.open() as handle:
        for line_number, raw in enumerate(handle, start=1):
            stripped = raw.strip()
            if stripped and not stripped.startswith("#"):
                lines.append((line_number, stripped))
    if not lines:
        raise ValidationError(f"{path}: no data rows found")
    return lines


def load_limit_rows(path: Path) -> list[LimitRow]:
    with path.open(newline="") as handle:
        reader = csv.DictReader(line for line in handle if not line.lstrip().startswith("#"))
        required = {"mass", *LIMIT_COLUMNS}
        missing = sorted(required - set(reader.fieldnames or ()))
        if missing:
            raise ValidationError(f"{path}: missing limit columns: {', '.join(missing)}")
        rows = []
        seen_masses = set()
        for line_number, raw in enumerate(reader, start=2):
            mass = finite_positive(raw["mass"], context=f"{path}:{line_number}:mass")
            if mass in seen_masses:
                raise ValidationError(f"{path}:{line_number}: duplicate mass {mass:g} GeV")
            values = tuple(
                finite_positive(raw[name], context=f"{path}:{line_number}:{name}")
                for name in LIMIT_COLUMNS
            )
            if any(left > right for left, right in zip(values, values[1:])):
                raise ValidationError(
                    f"{path}:{line_number}: expected cross-section quantiles are not ordered "
                    f"(m2s <= m1s <= median <= p1s <= p2s): {values}"
                )
            rows.append(LimitRow(mass, *values))
            seen_masses.add(mass)
    if len(rows) < 2:
        raise ValidationError(f"{path}: at least two mass points are required")
    return sorted(rows, key=lambda row: row.mass_GeV)


def _split_table_row(line: str, comma_separated: bool) -> list[str]:
    if comma_separated:
        return next(csv.reader([line]))
    return line.split()


def _lambda_from_curve(curve: str, mass_GeV: float, *, context: str) -> float:
    if curve == "LambdaEqMass":
        return mass_GeV / 1000.0
    match = re.fullmatch(r"Lambda([0-9]+(?:[p.][0-9]+)?)", curve)
    if not match:
        raise ValidationError(
            f"{context}: cannot derive Lambda from curve {curve!r}; use LambdaEqMass, "
            "Lambda10, Lambda15, etc., or provide a Lambda_TeV column"
        )
    return float(match.group(1).replace("p", "."))


def load_theory_points(path: Path) -> list[TheoryPoint]:
    """Load an already normalized sigma*B theory grid in fb.

    Supported schemas are either

    ``mass_GeV Lambda_TeV sigma_times_B_fb``

    or the repository curve format

    ``curve mass_GeV sigma_times_B_fb``.

    LO-only columns are intentionally not accepted: applying the retained
    k-factor exactly once belongs in theory-grid preparation, not plotting.
    """

    lines = _noncomment_lines(path)
    comma_separated = "," in lines[0][1]
    header = _split_table_row(lines[0][1], comma_separated)
    required_common = {"mass_GeV", "sigma_times_B_fb"}
    missing = sorted(required_common - set(header))
    if missing:
        hint = ""
        if "sigma_LO_fb" in header or "sigma_LO_pb" in header:
            hint = "; LO-only theory is not accepted—prepare sigma_times_B_fb with the retained k-factor first"
        raise ValidationError(f"{path}:{lines[0][0]}: missing theory columns: {', '.join(missing)}{hint}")
    if "Lambda_TeV" not in header and "curve" not in header:
        raise ValidationError(f"{path}:{lines[0][0]}: require Lambda_TeV or curve")

    points = []
    seen: dict[tuple[float, float], float] = {}
    for line_number, line in lines[1:]:
        parts = _split_table_row(line, comma_separated)
        if len(parts) != len(header):
            raise ValidationError(
                f"{path}:{line_number}: expected {len(header)} columns, got {len(parts)}"
            )
        row = dict(zip(header, parts))
        mass = finite_positive(row["mass_GeV"], context=f"{path}:{line_number}:mass_GeV")
        sigma = finite_positive(
            row["sigma_times_B_fb"], context=f"{path}:{line_number}:sigma_times_B_fb"
        )
        if "Lambda_TeV" in header:
            lambda_TeV = finite_positive(
                row["Lambda_TeV"], context=f"{path}:{line_number}:Lambda_TeV"
            )
            label = row.get("curve", f"Lambda{lambda_TeV:g}")
        else:
            label = row["curve"]
            lambda_TeV = _lambda_from_curve(
                label, mass, context=f"{path}:{line_number}:curve"
            )
            if not math.isfinite(lambda_TeV) or lambda_TeV <= 0:
                raise ValidationError(
                    f"{path}:{line_number}:curve: derived non-positive Lambda {lambda_TeV} TeV"
                )
        key = (mass, lambda_TeV)
        if key in seen:
            if not math.isclose(seen[key], sigma, rel_tol=1e-10, abs_tol=0.0):
                raise ValidationError(
                    f"{path}:{line_number}: conflicting duplicate theory point at "
                    f"mass={mass:g} GeV, Lambda={lambda_TeV:g} TeV"
                )
            continue
        seen[key] = sigma
        points.append(TheoryPoint(mass, lambda_TeV, sigma, label))
    if not points:
        raise ValidationError(f"{path}: no theory points found")
    return points


def load_legacy_power_fits(path: Path) -> list[LegacyPowerFit]:
    """Load the audited inverse formulas ``Lambda_GeV = A * sigma_fb**b``."""

    with path.open(newline="") as handle:
        reader = csv.DictReader(line for line in handle if not line.lstrip().startswith("#"))
        required = {
            "mass_GeV",
            "coefficient_GeV",
            "exponent",
            "sigma_fit_min_fb",
            "sigma_fit_max_fb",
            "fit_point_count",
            "source_formula",
            "source_label",
        }
        missing = sorted(required - set(reader.fieldnames or ()))
        if missing:
            raise ValidationError(
                f"{path}: missing legacy power-fit columns: {', '.join(missing)}"
            )
        fits = []
        seen_masses = set()
        for line_number, raw in enumerate(reader, start=2):
            mass = finite_positive(raw["mass_GeV"], context=f"{path}:{line_number}:mass_GeV")
            if mass in seen_masses:
                raise ValidationError(f"{path}:{line_number}: duplicate mass {mass:g} GeV")
            coefficient = finite_positive(
                raw["coefficient_GeV"],
                context=f"{path}:{line_number}:coefficient_GeV",
            )
            try:
                exponent = float(raw["exponent"])
            except (TypeError, ValueError) as exc:
                raise ValidationError(
                    f"{path}:{line_number}:exponent: expected a number"
                ) from exc
            if not math.isfinite(exponent) or exponent >= 0:
                raise ValidationError(
                    f"{path}:{line_number}:exponent: expected a finite negative value"
                )
            sigma_min = finite_positive(
                raw["sigma_fit_min_fb"],
                context=f"{path}:{line_number}:sigma_fit_min_fb",
            )
            sigma_max = finite_positive(
                raw["sigma_fit_max_fb"],
                context=f"{path}:{line_number}:sigma_fit_max_fb",
            )
            if sigma_min >= sigma_max:
                raise ValidationError(
                    f"{path}:{line_number}: require sigma_fit_min_fb < sigma_fit_max_fb"
                )
            try:
                point_count = int(raw["fit_point_count"])
            except (TypeError, ValueError) as exc:
                raise ValidationError(
                    f"{path}:{line_number}:fit_point_count: expected an integer"
                ) from exc
            if point_count < 2:
                raise ValidationError(
                    f"{path}:{line_number}:fit_point_count: expected at least two points"
                )
            fits.append(
                LegacyPowerFit(
                    mass,
                    coefficient,
                    exponent,
                    sigma_min,
                    sigma_max,
                    point_count,
                    raw["source_formula"],
                    raw["source_label"],
                )
            )
            seen_masses.add(mass)
    if len(fits) < 2:
        raise ValidationError(f"{path}: at least two legacy power fits are required")
    return sorted(fits, key=lambda fit: fit.mass_GeV)


def load_legacy_manual_point(path: Path, channel: str) -> LegacyManualPoint:
    """Load one explicitly hardcoded legacy compositeness point."""

    with path.open(newline="") as handle:
        reader = csv.DictReader(line for line in handle if not line.lstrip().startswith("#"))
        required = {
            "channel",
            "mass_GeV",
            "limit_source_mass_GeV",
            *LAMBDA_COLUMNS,
            "source_label",
        }
        missing = sorted(required - set(reader.fieldnames or ()))
        if missing:
            raise ValidationError(
                f"{path}: missing legacy manual-point columns: {', '.join(missing)}"
            )
        matches = []
        for line_number, raw in enumerate(reader, start=2):
            if raw["channel"] != channel:
                continue
            values = tuple(
                finite_positive(raw[name], context=f"{path}:{line_number}:{name}")
                for name in LAMBDA_COLUMNS
            )
            if any(left < right for left, right in zip(values, values[1:])):
                raise ValidationError(
                    f"{path}:{line_number}: manual Lambda quantiles must satisfy "
                    "m2s >= m1s >= median >= p1s >= p2s"
                )
            matches.append(
                LegacyManualPoint(
                    channel=channel,
                    mass_GeV=finite_positive(
                        raw["mass_GeV"], context=f"{path}:{line_number}:mass_GeV"
                    ),
                    limit_source_mass_GeV=finite_positive(
                        raw["limit_source_mass_GeV"],
                        context=f"{path}:{line_number}:limit_source_mass_GeV",
                    ),
                    lambda_m2s_TeV=values[0],
                    lambda_m1s_TeV=values[1],
                    lambda_median_TeV=values[2],
                    lambda_p1s_TeV=values[3],
                    lambda_p2s_TeV=values[4],
                    source_label=raw["source_label"],
                )
            )
    if len(matches) != 1:
        raise ValidationError(
            f"{path}: expected exactly one manual point for channel {channel}, "
            f"found {len(matches)}"
        )
    return matches[0]


def group_theory_points(points: Iterable[TheoryPoint]) -> dict[float, list[TheoryPoint]]:
    grouped: dict[float, list[TheoryPoint]] = {}
    for point in points:
        grouped.setdefault(point.mass_GeV, []).append(point)
    return {mass: sorted(values, key=lambda p: p.lambda_TeV) for mass, values in grouped.items()}


def validate_mass_theory(
    mass_GeV: float,
    points: Sequence[TheoryPoint],
    *,
    min_points: int = 2,
    include_lambda_below_mass: bool = False,
) -> list[TheoryPoint]:
    validity_floor = mass_GeV / 1000.0
    tolerance = max(1e-12, validity_floor * 1e-10)
    valid = (
        list(points)
        if include_lambda_below_mass
        else [point for point in points if point.lambda_TeV + tolerance >= validity_floor]
    )
    if len(valid) < min_points:
        region = (
            "the full source grid"
            if include_lambda_below_mass
            else f"the valid region Lambda >= M* ({validity_floor:g} TeV)"
        )
        raise ValidationError(
            f"mass {mass_GeV:g} GeV: need at least {min_points} theory points in "
            f"{region}, found {len(valid)}"
        )
    for left, right in zip(valid, valid[1:]):
        if not left.lambda_TeV < right.lambda_TeV:
            raise ValidationError(f"mass {mass_GeV:g} GeV: duplicate or unordered Lambda values")
        if not left.sigma_times_B_fb > right.sigma_times_B_fb:
            raise ValidationError(
                f"mass {mass_GeV:g} GeV: theory sigma*B must strictly decrease with Lambda; "
                f"got {left.sigma_times_B_fb:g} fb at {left.lambda_TeV:g} TeV and "
                f"{right.sigma_times_B_fb:g} fb at {right.lambda_TeV:g} TeV"
            )
    return valid


def invert_theory(points: Sequence[TheoryPoint], target_fb: float, *, mass_GeV: float) -> float:
    """Invert sigma(Lambda) by piecewise log-log interpolation, without extrapolation."""

    sigma_max = points[0].sigma_times_B_fb
    sigma_min = points[-1].sigma_times_B_fb
    tolerance = 1e-12
    if target_fb > sigma_max * (1.0 + tolerance) or target_fb < sigma_min * (1.0 - tolerance):
        raise ValidationError(
            f"mass {mass_GeV:g} GeV: limit {target_fb:.8g} fb is outside theory bracket "
            f"[{sigma_min:.8g}, {sigma_max:.8g}] fb for Lambda in "
            f"[{points[0].lambda_TeV:g}, {points[-1].lambda_TeV:g}] TeV"
        )
    for point in points:
        if math.isclose(target_fb, point.sigma_times_B_fb, rel_tol=1e-12, abs_tol=0.0):
            return point.lambda_TeV
    for left, right in zip(points, points[1:]):
        if left.sigma_times_B_fb >= target_fb >= right.sigma_times_B_fb:
            log_sigma_left = math.log(left.sigma_times_B_fb)
            fraction = (math.log(target_fb) - log_sigma_left) / (
                math.log(right.sigma_times_B_fb) - log_sigma_left
            )
            log_lambda = math.log(left.lambda_TeV) + fraction * (
                math.log(right.lambda_TeV) - math.log(left.lambda_TeV)
            )
            return math.exp(log_lambda)
    raise AssertionError("validated theory bracket did not contain target")


def invert_legacy_power(fit: LegacyPowerFit, target_fb: float) -> float:
    """Evaluate the exact rounded inverse formula stored in the legacy workbook."""

    if not math.isfinite(target_fb) or target_fb <= 0:
        raise ValidationError(
            f"mass {fit.mass_GeV:g} GeV: legacy power inversion requires positive sigma"
        )
    return fit.coefficient_GeV * target_fb**fit.exponent / 1000.0


def _outside_fit_range(fit: LegacyPowerFit, target_fb: float) -> bool:
    tolerance = 1e-12
    return (
        target_fb < fit.sigma_fit_min_fb * (1.0 - tolerance)
        or target_fb > fit.sigma_fit_max_fb * (1.0 + tolerance)
    )


def convert_limits(
    limits: Sequence[LimitRow],
    theory_points: Sequence[TheoryPoint],
    *,
    allow_partial: bool = False,
    include_lambda_below_mass: bool = False,
) -> tuple[list[ConvertedRow], list[str]]:
    theory_by_mass = group_theory_points(theory_points)
    converted = []
    skipped = []
    for row in limits:
        try:
            points = validate_mass_theory(
                row.mass_GeV,
                theory_by_mass.get(row.mass_GeV, ()),
                include_lambda_below_mass=include_lambda_below_mass,
            )
            lambdas = tuple(
                invert_theory(points, value, mass_GeV=row.mass_GeV) for value in row.values()
            )
            if any(left < right for left, right in zip(lambdas, lambdas[1:])):
                raise ValidationError(
                    f"mass {row.mass_GeV:g} GeV: converted Lambda quantiles are not ordered "
                    f"(m2s >= m1s >= median >= p1s >= p2s): {lambdas}"
                )
            validity_floor = row.mass_GeV / 1000.0
            band_enters_below_mstar = lambdas[-1] < validity_floor * (1.0 - 1e-10)
            if band_enters_below_mstar and not include_lambda_below_mass:
                raise ValidationError(
                    f"mass {row.mass_GeV:g} GeV: 95% lower band enters Lambda < M*"
                )
            converted.append(
                ConvertedRow(
                    row.mass_GeV,
                    *row.values(),
                    *lambdas,
                    points[0].lambda_TeV,
                    points[-1].lambda_TeV,
                    points[0].sigma_times_B_fb,
                    points[-1].sigma_times_B_fb,
                    lambdas[2] < validity_floor * (1.0 - 1e-10),
                    band_enters_below_mstar,
                    "grid_loglog_interpolation",
                    False,
                    False,
                    False,
                    False,
                    False,
                    row.mass_GeV,
                    False,
                )
            )
        except ValidationError as exc:
            if not allow_partial:
                raise
            skipped.append(str(exc))
    if len(converted) < 2:
        raise ValidationError(
            f"only {len(converted)} mass point(s) have complete theory coverage; need at least two"
        )
    if not allow_partial and len(converted) != len(limits):
        raise AssertionError("strict conversion unexpectedly skipped masses")
    return converted, skipped


def convert_limits_legacy_power(
    limits: Sequence[LimitRow],
    fits: Sequence[LegacyPowerFit],
    *,
    allow_partial: bool = False,
) -> tuple[list[ConvertedRow], list[str]]:
    """Apply the recovered mass-specific legacy inverse power formulas.

    The formulas are defined for any positive cross section.  Values outside
    each chart's original fit-input range are retained and explicitly marked
    as extrapolations in the conversion table and metadata.
    """

    fits_by_mass = {fit.mass_GeV: fit for fit in fits}
    converted = []
    skipped = []
    for row in limits:
        fit = fits_by_mass.get(row.mass_GeV)
        if fit is None:
            message = (
                f"mass {row.mass_GeV:g} GeV: no recovered legacy power formula"
            )
            if not allow_partial:
                raise ValidationError(message)
            skipped.append(message)
            continue
        lambdas = tuple(invert_legacy_power(fit, value) for value in row.values())
        if any(left < right for left, right in zip(lambdas, lambdas[1:])):
            raise ValidationError(
                f"mass {row.mass_GeV:g} GeV: converted Lambda quantiles are not ordered "
                f"(m2s >= m1s >= median >= p1s >= p2s): {lambdas}"
            )
        extrapolated = tuple(_outside_fit_range(fit, value) for value in row.values())
        validity_floor = row.mass_GeV / 1000.0
        lambda_at_sigma_max = invert_legacy_power(fit, fit.sigma_fit_max_fb)
        lambda_at_sigma_min = invert_legacy_power(fit, fit.sigma_fit_min_fb)
        converted.append(
            ConvertedRow(
                row.mass_GeV,
                *row.values(),
                *lambdas,
                lambda_at_sigma_max,
                lambda_at_sigma_min,
                fit.sigma_fit_max_fb,
                fit.sigma_fit_min_fb,
                lambdas[2] < validity_floor * (1.0 - 1e-10),
                lambdas[-1] < validity_floor * (1.0 - 1e-10),
                "legacy_power_formula",
                *extrapolated,
                row.mass_GeV,
                False,
            )
        )
    if len(converted) < 2:
        raise ValidationError(
            f"only {len(converted)} mass point(s) have legacy power formulas; need at least two"
        )
    return converted, skipped


def append_legacy_manual_point(
    limits: Sequence[LimitRow],
    rows: Sequence[ConvertedRow],
    skipped: Sequence[str],
    point: LegacyManualPoint,
) -> tuple[list[ConvertedRow], list[str]]:
    """Append the recovered 230719 manual point using its declared source mass."""

    if any(math.isclose(row.mass_GeV, point.mass_GeV) for row in rows):
        raise ValidationError(
            f"mass {point.mass_GeV:g} GeV is already converted; refusing manual override"
        )
    source = next(
        (
            row
            for row in limits
            if math.isclose(row.mass_GeV, point.limit_source_mass_GeV)
        ),
        None,
    )
    if source is None:
        raise ValidationError(
            f"manual mass {point.mass_GeV:g} GeV requires limit source mass "
            f"{point.limit_source_mass_GeV:g} GeV"
        )
    lambdas = point.lambda_values()
    validity_floor = point.mass_GeV / 1000.0
    manual_row = ConvertedRow(
        point.mass_GeV,
        *source.values(),
        *lambdas,
        None,
        None,
        None,
        None,
        lambdas[2] < validity_floor * (1.0 - 1e-10),
        lambdas[-1] < validity_floor * (1.0 - 1e-10),
        "legacy_manual_hardcoded_230719",
        False,
        False,
        False,
        False,
        False,
        point.limit_source_mass_GeV,
        True,
    )
    retained_skips = [
        message
        for message in skipped
        if not message.startswith(f"mass {point.mass_GeV:g} GeV:")
    ]
    return sorted([*rows, manual_row], key=lambda row: row.mass_GeV), retained_skips


def write_conversion_csv(rows: Sequence[ConvertedRow], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(asdict(rows[0]))
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_metadata(
    path: Path,
    *,
    args: argparse.Namespace,
    limits_path: Path,
    theory_path: Path | None,
    legacy_power_path: Path | None,
    legacy_fits: Sequence[LegacyPowerFit],
    legacy_manual_path: Path | None,
    legacy_manual_point: LegacyManualPoint | None,
    rows: Sequence[ConvertedRow],
    total_limit_rows: int,
    skipped: Sequence[str],
    x_max: float,
) -> None:
    below_mstar_masses = [
        row.mass_GeV for row in rows if row.lambda_band_enters_below_mstar
    ]
    median_below_mstar_masses = [
        row.mass_GeV for row in rows if row.lambda_median_below_mstar
    ]
    extrapolated_masses = [
        row.mass_GeV for row in rows if any(row.extrapolated_values())
    ]
    extrapolated_quantile_count = sum(
        sum(row.extrapolated_values()) for row in rows
    )
    if args.conversion_mode == "legacy-power":
        status = (
            "legacy_power_extrapolation_partial_mass_grid"
            if skipped
            else "legacy_power_extrapolation"
        )
        validity = "legacy power formulas retained across Lambda = M* boundary"
        interpolation = None
        extrapolation = bool(extrapolated_quantile_count)
        if legacy_manual_point:
            status += "_with_manual_6000"
    elif args.include_lambda_below_mass:
        status = (
            "partial_theory_coverage_with_lambda_below_mstar"
            if skipped
            else "complete_with_lambda_below_mstar"
        )
        validity = "Lambda < M* solutions retained inside the source theory grid"
        interpolation = "piecewise linear in log(Lambda) versus log(sigma*B)"
        extrapolation = False
    else:
        status = "partial_theory_coverage" if skipped else "complete"
        validity = "Lambda >= M*"
        interpolation = "piecewise linear in log(Lambda) versus log(sigma*B)"
        extrapolation = False
    payload = {
        "status": status,
        "channel": args.channel,
        "blind_expected_only": True,
        "conversion_mode": args.conversion_mode,
        "interpolation": interpolation,
        "extrapolation": extrapolation,
        "extrapolated_quantile_count": extrapolated_quantile_count,
        "extrapolated_masses_GeV": extrapolated_masses,
        "validity_requirement": validity,
        "include_lambda_below_mass": args.include_lambda_below_mass,
        "lambda_band_below_mstar_mass_count": len(below_mstar_masses),
        "lambda_band_below_mstar_masses_GeV": below_mstar_masses,
        "lambda_median_below_mstar_mass_count": len(median_below_mstar_masses),
        "lambda_median_below_mstar_masses_GeV": median_below_mstar_masses,
        "limits_input": str(limits_path),
        "limits_input_sha256": sha256(limits_path),
        "theory_input": str(theory_path) if theory_path else None,
        "theory_input_sha256": sha256(theory_path) if theory_path else None,
        "legacy_power_fit_input": str(legacy_power_path) if legacy_power_path else None,
        "legacy_power_fit_input_sha256": (
            sha256(legacy_power_path) if legacy_power_path else None
        ),
        "legacy_power_fit_basis": (
            "cached workbook average[fb] before retained NLO k-factor"
            if legacy_power_path
            else None
        ),
        "legacy_manual_6000_included": legacy_manual_point is not None,
        "legacy_manual_point_input": (
            str(legacy_manual_path) if legacy_manual_path else None
        ),
        "legacy_manual_point_input_sha256": (
            sha256(legacy_manual_path) if legacy_manual_path else None
        ),
        "legacy_manual_point": (
            asdict(legacy_manual_point) if legacy_manual_point else None
        ),
        "legacy_power_formulas": [asdict(fit) for fit in legacy_fits],
        "limit_mass_count": total_limit_rows,
        "plotted_mass_count": len(rows),
        "plotted_masses_GeV": [row.mass_GeV for row in rows],
        "x_axis_min_GeV": args.x_min,
        "x_axis_max_GeV": x_max,
        "skipped": list(skipped),
        "cms_extra_text": args.cms_extra_text,
        "luminosity_label": args.luminosity_label,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def draw_plot(
    rows: Sequence[ConvertedRow],
    *,
    channel: str,
    output_prefix: Path,
    partial: bool,
    conversion_mode: str,
    legacy_manual_included: bool,
    show_conversion_label: bool,
    cms_extra_text: str,
    luminosity_label: str,
    x_min: float,
    x_max: float,
    plot_title: str,
    y_max: float | None,
    dpi: int,
) -> list[Path]:
    os.environ.setdefault("MPLCONFIGDIR", f"/u/user/yulee/tmp/matplotlib-{os.getuid()}")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    try:
        import mplhep as hep

        hep.style.use("CMS")
    except ImportError:
        pass

    masses = [row.mass_GeV for row in rows]
    median = [row.lambda_median_TeV for row in rows]
    band68_low = [row.lambda_p1s_TeV for row in rows]
    band68_high = [row.lambda_m1s_TeV for row in rows]
    band95_low = [row.lambda_p2s_TeV for row in rows]
    band95_high = [row.lambda_m2s_TeV for row in rows]

    fig, ax = plt.subplots(figsize=(8.2, 7.3))
    yellow = "#ffcc00"
    green = "#00b83f"
    band95 = ax.fill_between(
        masses,
        band95_low,
        band95_high,
        color=yellow,
        linewidth=0,
        label="95% expected",
        zorder=2,
    )
    band68 = ax.fill_between(
        masses,
        band68_low,
        band68_high,
        color=green,
        linewidth=0,
        label="68% expected",
        zorder=3,
    )
    median_line, = ax.plot(
        masses, median, color="black", linestyle=(0, (2.2, 2.2)), linewidth=1.7,
        label="Median expected",
        zorder=6,
    )
    ax.fill_between(
        [x_min, x_max],
        0,
        [x_min / 1000.0, x_max / 1000.0],
        facecolor="none",
        edgecolor="#9a9a9a",
        linewidth=0.5,
        hatch="////",
        zorder=4,
    )
    ax.plot(
        [x_min, x_max],
        [x_min / 1000.0, x_max / 1000.0],
        color="#707070",
        linewidth=0.8,
        zorder=5,
    )

    lepton = "e" if channel == "eeg" else r"\mu"
    ax.set_xlabel(rf"$M_{{{lepton}^{{\star}}}}$ (GeV)", fontsize=20)
    ax.set_ylabel(r"$\Lambda$ (TeV)", fontsize=20)
    ax.set_xlim(x_min, x_max)
    major_ticks = [x_min] + [
        float(value)
        for value in range(1000, int(x_max) + 1, 1000)
        if not math.isclose(float(value), x_min)
    ]
    ax.set_xticks(major_ticks)
    auto_y_max = max(band95_high) * 1.16
    ax.set_ylim(0, y_max if y_max is not None else auto_y_max)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5.0))
    ax.yaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(1.0))
    ax.grid(False)
    ax.tick_params(
        axis="both", which="both", direction="in", top=True, right=True, labelsize=15
    )

    fig.suptitle(plot_title, fontsize=21, y=0.985)
    ax.text(0.045, 0.955, "CMS", transform=ax.transAxes, fontsize=22, fontweight="bold", va="top")
    ax.text(
        0.045,
        0.895,
        cms_extra_text,
        transform=ax.transAxes,
        fontsize=15,
        style="italic",
        va="top",
    )
    ax.text(
        1.0,
        1.015,
        luminosity_label,
        transform=ax.transAxes,
        fontsize=15,
        ha="right",
        va="bottom",
    )
    ax.text(
        0.55,
        0.075,
        rf"$\Lambda < M_{{{lepton}^{{\star}}}}$",
        transform=ax.transAxes,
        fontsize=14,
        ha="center",
    )
    if partial:
        ax.text(
            0.5,
            0.44,
            "PARTIAL THEORY COVERAGE",
            transform=ax.transAxes,
            fontsize=17,
            fontweight="bold",
            color="#8b1a1a",
            ha="center",
            rotation=18,
            alpha=0.82,
        )
    if conversion_mode == "legacy-power" and show_conversion_label:
        reproduction_label = (
            "Legacy power-law + manual 6000 reproduction"
            if legacy_manual_included
            else "Legacy power-law reproduction"
        )
        ax.text(
            0.98,
            0.39,
            reproduction_label,
            transform=ax.transAxes,
            ha="right",
            fontsize=10.5,
            color="#7a2020",
        )

    handles = [median_line, band68, band95]
    labels = ["Median expected", "68% expected", "95% expected"]
    ax.legend(
        handles,
        labels,
        title="95% CL upper limits",
        loc="upper right",
        bbox_to_anchor=(0.985, 0.84),
        frameon=False,
        fontsize=12,
        title_fontsize=12,
    )
    ax.text(
        0.98,
        0.35 if conversion_mode == "legacy-power" else 0.025,
        "Blind expected-only",
        transform=ax.transAxes,
        ha="right",
        fontsize=10.5,
        color="#4f4f4f",
    )
    fig.subplots_adjust(left=0.14, right=0.97, bottom=0.13, top=0.88)

    output_prefix.parent.mkdir(parents=True, exist_ok=True)
    outputs = []
    for suffix in (".pdf", ".png"):
        path = output_prefix.with_suffix(suffix)
        fig.savefig(path, dpi=dpi, bbox_inches="tight", pad_inches=0.03)
        outputs.append(path)
    plt.close(fig)
    return outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", choices=("eeg", "mmg"), required=True)
    parser.add_argument("--limits-csv", type=Path, required=True)
    parser.add_argument(
        "--conversion-mode",
        choices=("grid", "legacy-power"),
        default="grid",
        help="Strict grid inversion (default) or explicit recovered legacy power formulas",
    )
    parser.add_argument("--theory-grid", type=Path)
    parser.add_argument(
        "--legacy-power-fits",
        type=Path,
        default=DEFAULT_LEGACY_POWER_FITS,
        help="Audited coefficient table used only by --conversion-mode legacy-power",
    )
    parser.add_argument(
        "--include-legacy-manual-6000",
        action="store_true",
        help=(
            "Append the hardcoded 230719 6000 GeV point, which reuses the "
            "5000 GeV cross-section limit"
        ),
    )
    parser.add_argument(
        "--legacy-manual-points",
        type=Path,
        default=DEFAULT_LEGACY_MANUAL_POINTS,
        help="Audited hardcoded-point table used by --include-legacy-manual-6000",
    )
    parser.add_argument(
        "--output-prefix",
        type=Path,
        required=True,
        help="Output path without extension; writes .csv, .json, .pdf, and .png",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Diagnostic only: skip masses without complete theory brackets and watermark the plot",
    )
    parser.add_argument(
        "--include-lambda-below-mass",
        action="store_true",
        help=(
            "Retain bracketed Lambda < M* solutions and show them in the hatched "
            "region; no theory extrapolation is performed"
        ),
    )
    parser.add_argument("--cms-extra-text", default="Work in progress")
    parser.add_argument("--luminosity-label", default=r"101.2 fb$^{-1}$ (13 TeV)")
    parser.add_argument("--plot-title", default="Expected compositeness-scale limits")
    parser.add_argument(
        "--hide-conversion-label",
        action="store_true",
        help=(
            "Hide the legacy-conversion note inside the figure; conversion and "
            "manual-endpoint provenance remain in CSV/JSON outputs"
        ),
    )
    parser.add_argument("--x-min", type=float, default=250.0)
    parser.add_argument(
        "--x-max",
        type=float,
        help="Maximum plotted/input mass in GeV (default: largest limit mass)",
    )
    parser.add_argument("--y-max", type=float)
    parser.add_argument("--dpi", type=int, default=240)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing output artifacts",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate and convert, writing only CSV and JSON (no plot)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.y_max is not None and (not math.isfinite(args.y_max) or args.y_max <= 0):
        parser.error("--y-max must be finite and positive")
    if args.dpi <= 0:
        parser.error("--dpi must be positive")
    if not math.isfinite(args.x_min) or args.x_min < 0:
        parser.error("--x-min must be finite and non-negative")
    if args.x_max is not None and (
        not math.isfinite(args.x_max) or args.x_max <= args.x_min
    ):
        parser.error("--x-max must be finite and greater than --x-min")
    if args.conversion_mode == "grid" and args.theory_grid is None:
        parser.error("--theory-grid is required with --conversion-mode grid")
    if args.conversion_mode == "legacy-power" and args.include_lambda_below_mass:
        parser.error(
            "--include-lambda-below-mass is a grid-mode option; legacy-power always "
            "retains converted values across Lambda = M*"
        )
    if args.include_legacy_manual_6000 and args.conversion_mode != "legacy-power":
        parser.error("--include-legacy-manual-6000 requires --conversion-mode legacy-power")
    suffixes = [".csv", ".json"] if args.validate_only else [".csv", ".json", ".pdf", ".png"]
    planned_outputs = [args.output_prefix.with_suffix(suffix) for suffix in suffixes]
    existing_outputs = [path for path in planned_outputs if path.exists()]
    if existing_outputs and not args.force:
        parser.error(
            "refusing to overwrite existing output(s); choose a fresh --output-prefix or pass "
            f"--force: {', '.join(str(path) for path in existing_outputs)}"
        )
    try:
        limits = load_limit_rows(args.limits_csv)
        if args.x_max is not None:
            limits = [row for row in limits if row.mass_GeV <= args.x_max]
            if not limits:
                raise ValidationError(
                    f"no limit masses remain at or below --x-max {args.x_max:g}"
                )
        theory_path = args.theory_grid if args.conversion_mode == "grid" else None
        legacy_power_path = (
            args.legacy_power_fits if args.conversion_mode == "legacy-power" else None
        )
        legacy_fits: list[LegacyPowerFit] = []
        legacy_manual_path: Path | None = None
        legacy_manual_point: LegacyManualPoint | None = None
        if args.conversion_mode == "grid":
            theory = load_theory_points(args.theory_grid)
            converted, skipped = convert_limits(
                limits,
                theory,
                allow_partial=args.allow_partial,
                include_lambda_below_mass=args.include_lambda_below_mass,
            )
        else:
            legacy_fits = load_legacy_power_fits(args.legacy_power_fits)
            converted, skipped = convert_limits_legacy_power(
                limits,
                legacy_fits,
                allow_partial=args.allow_partial,
            )
            if args.include_legacy_manual_6000:
                legacy_manual_path = args.legacy_manual_points
                legacy_manual_point = load_legacy_manual_point(
                    legacy_manual_path, args.channel
                )
                converted, skipped = append_legacy_manual_point(
                    limits, converted, skipped, legacy_manual_point
                )
        x_max = args.x_max if args.x_max is not None else max(row.mass_GeV for row in limits)
        if args.x_min >= x_max:
            raise ValidationError(
                f"--x-min ({args.x_min:g}) must be below x-axis maximum ({x_max:g})"
            )
    except (OSError, ValidationError) as exc:
        parser.error(str(exc))

    csv_path = args.output_prefix.with_suffix(".csv")
    json_path = args.output_prefix.with_suffix(".json")
    write_conversion_csv(converted, csv_path)
    write_metadata(
        json_path,
        args=args,
        limits_path=args.limits_csv,
        theory_path=theory_path,
        legacy_power_path=legacy_power_path,
        legacy_fits=legacy_fits,
        legacy_manual_path=legacy_manual_path,
        legacy_manual_point=legacy_manual_point,
        rows=converted,
        total_limit_rows=len(limits),
        skipped=skipped,
        x_max=x_max,
    )
    outputs = [csv_path, json_path]
    if not args.validate_only:
        outputs.extend(
            draw_plot(
                converted,
                channel=args.channel,
                output_prefix=args.output_prefix,
                partial=bool(skipped) and args.conversion_mode == "grid",
                conversion_mode=args.conversion_mode,
                legacy_manual_included=legacy_manual_point is not None,
                show_conversion_label=not args.hide_conversion_label,
                cms_extra_text=args.cms_extra_text,
                luminosity_label=args.luminosity_label,
                x_min=args.x_min,
                x_max=x_max,
                plot_title=args.plot_title,
                y_max=args.y_max,
                dpi=args.dpi,
            )
        )
    print(f"Converted {len(converted)}/{len(limits)} mass points")
    for message in skipped:
        print(f"SKIP: {message}", file=sys.stderr)
    for path in outputs:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
