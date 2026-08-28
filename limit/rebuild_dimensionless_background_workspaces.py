#!/usr/bin/env python3
"""Build candidate limit workspaces with the bias-validated background model.

The input data and signal PDF are copied from the validated v5 workspace.  The
legacy background envelope is replaced by the three-family, dimensionless
orthogonal-Dijet basis used in the final bias validation.  Background
parameters and the discrete index are decorrelated by year-channel while the
signal nuisance model is left unchanged.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from utils import workspace_builder as wb


BASIS_NAME = "dimensionless_rawmapped_fixed_endpoint_orthodijet"
DIJET_BOUND_POLICY = "general_all_masses"
ATLAS2_BOUND_POLICY = "validated_2018e_m0p2_other_0p2"
DEFAULT_ATLAS2_MIN = 0.2
DEFAULT_2018E_ATLAS2_MIN = -0.2
DEFAULT_PRODUCTION = Path(__file__).resolve().parent / "AN260710_limit_20260710"
YEAR_CHANNELS = {
    "2017e": ("2017", "eeg", "17e"),
    "2018e": ("2018", "eeg", "18e"),
    "2017m": ("2017", "mmg", "17m"),
    "2018m": ("2018", "mmg", "18m"),
}


@dataclass(frozen=True)
class ParameterSpec:
    base_name: str
    initial: float
    minimum: float | None = None
    maximum: float | None = None
    constant: bool = False


@dataclass(frozen=True)
class ModelSpec:
    name: str
    pdf_name: str
    formula: str
    parameters: tuple[ParameterSpec, ...]


def parse_masses(value: str) -> set[int]:
    masses = {int(token.strip()) for token in value.split(",") if token.strip()}
    if not masses or any(mass <= 0 for mass in masses):
        raise argparse.ArgumentTypeError("masses must be positive integers")
    return masses


def background_model_specs(
    mass: int,
    observable: str = "mllg",
    pivot_gev: float = wb.ORTHOGONAL_DIJET_PIVOT_GEV,
    atlas2_min: float = DEFAULT_ATLAS2_MIN,
) -> tuple[ModelSpec, ...]:
    """Return the candidate p7p5 parameterization with general Dijet bounds."""
    if mass <= 0:
        raise ValueError("mass must be positive")
    if not math.isfinite(pivot_gev) or pivot_gev <= 0:
        raise ValueError("pivot_gev must be finite and positive")
    if not math.isfinite(atlas2_min) or atlas2_min >= 1.0:
        raise ValueError("atlas2_min must be finite and below the Atlas seed")

    x = f"({observable}/13000.)"
    mass_pivot = mass / 13000.0
    dijet_pivot = pivot_gev / 13000.0
    z_mass = f"log({x}/{mass_pivot:.12g})"
    z_dijet = f"log({x}/{dijet_pivot:.12g})"

    dijet = wb.dimensionless_dijet_fit_seed(None, mass, centered_log=False)
    dijet = wb.transformed_log_pair_at_pivot(*dijet, pivot_gev)

    vv = wb.transformed_raw_denominator_pair(
        3.0, 0.5, -10.0, 10.0, -0.5, 2.3 if mass == 250 else 2.0, mass
    )
    atlas = wb.transformed_raw_denominator_pair(
        -1.0, 1.0, -12.0, 2.0, atlas2_min, 2.2 if mass == 250 else 1.8, mass
    )

    return (
        ModelSpec(
            "dijet",
            "dijet2",
            f"pow({x},dijet_0+dijet_1*{z_dijet})",
            (
                ParameterSpec("dijet_0", round(dijet[0], 6), round(dijet[2], 1), round(dijet[3], 1)),
                ParameterSpec("dijet_1", round(dijet[1], 6), round(dijet[4], 1), round(dijet[5], 1)),
            ),
        ),
        ModelSpec(
            "vv",
            "vv2",
            f"pow(1-{x},vv_0)*exp(-(vv_1*{z_mass}+vv_2*pow({z_mass},2)))",
            (
                ParameterSpec("vv_0", 10.0, constant=True),
                ParameterSpec("vv_1", round(vv[0], 6), round(vv[2], 3), round(vv[3], 3)),
                ParameterSpec("vv_2", round(vv[1], 6), round(vv[4], 3), round(vv[5], 3)),
            ),
        ),
        ModelSpec(
            "atlas",
            "atlas2",
            f"pow(1-pow({x},1./3.),atlas_0)*exp(-(atlas_1*{z_mass}+atlas_2*pow({z_mass},2)))",
            (
                ParameterSpec("atlas_0", 10.0, constant=True),
                ParameterSpec("atlas_1", round(atlas[0], 6), round(atlas[2], 3), round(atlas[3], 3)),
                ParameterSpec("atlas_2", round(atlas[1], 6), round(atlas[4], 3), round(atlas[5], 3)),
            ),
        ),
    )


def replace_parameter_names(formula: str, suffix: str, specs: tuple[ParameterSpec, ...]) -> str:
    result = formula
    for parameter in specs:
        result = re.sub(
            rf"\b{re.escape(parameter.base_name)}\b",
            f"{parameter.base_name}_{suffix}",
            result,
        )
    return result


def analytic_log_density(model: str, mass: int, mllg: float, values: dict[str, float], pivot_gev: float) -> float:
    x = mllg / 13000.0
    if not 0.0 < x < 1.0:
        return math.nan
    if model == "dijet":
        z = math.log(x / (pivot_gev / 13000.0))
        return (values["dijet_0"] + values["dijet_1"] * z) * math.log(x)
    z = math.log(x / (mass / 13000.0))
    if model == "vv":
        return values["vv_0"] * math.log1p(-x) - values["vv_1"] * z - values["vv_2"] * z * z
    if model == "atlas":
        return (
            values["atlas_0"] * math.log1p(-(x ** (1.0 / 3.0)))
            - values["atlas_1"] * z
            - values["atlas_2"] * z * z
        )
    raise ValueError(f"unsupported model: {model}")


def domain_corner_audit(spec: ModelSpec, mass: int, pivot_gev: float) -> tuple[bool, float, float]:
    choices = []
    for parameter in spec.parameters:
        if parameter.constant:
            choices.append((parameter.initial,))
        else:
            choices.append((parameter.minimum, parameter.maximum))

    minimum = math.inf
    maximum = -math.inf
    grid = [250.0 + 50.0 * index for index in range(176)]
    for corner in itertools.product(*choices):
        values = {
            parameter.base_name: float(value)
            for parameter, value in zip(spec.parameters, corner)
        }
        for mllg in grid:
            log_value = analytic_log_density(spec.name, mass, mllg, values, pivot_gev)
            if not math.isfinite(log_value):
                return False, minimum, maximum
            minimum = min(minimum, log_value)
            maximum = max(maximum, log_value)
    return True, minimum, maximum


def import_root():
    try:
        import ROOT  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "PyROOT is required. Enter CMSSW with cmsenv before running this script."
        ) from exc
    ROOT.gROOT.SetBatch(True)
    if ROOT.gSystem.Load("libHiggsAnalysisCombinedLimit.so") < 0:
        raise RuntimeError("failed to load libHiggsAnalysisCombinedLimit.so")
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.WARNING)
    return ROOT


def make_pdf(ROOT, obs, spec: ModelSpec, suffix: str):
    parameters = []
    for parameter in spec.parameters:
        name = f"{parameter.base_name}_{suffix}"
        if parameter.constant:
            variable = ROOT.RooRealVar(name, name, parameter.initial)
            variable.setConstant(True)
        else:
            variable = ROOT.RooRealVar(
                name,
                name,
                parameter.initial,
                parameter.minimum,
                parameter.maximum,
            )
        parameters.append(variable)

    args = ROOT.RooArgList(obs)
    for parameter in parameters:
        args.add(parameter)
    formula = replace_parameter_names(spec.formula, suffix, spec.parameters)
    pdf = ROOT.RooGenericPdf(spec.pdf_name, spec.pdf_name, formula, args)
    return pdf, parameters, formula


def fit_start_points(specs: tuple[ParameterSpec, ...]) -> list[tuple[float, ...]]:
    nominal = tuple(parameter.initial for parameter in specs)
    starts = [nominal]
    curvature_index = next(
        (
            index
            for index, parameter in enumerate(specs)
            if parameter.base_name.endswith("_2") and not parameter.constant
        ),
        None,
    )
    if curvature_index is None:
        return starts

    curvature = specs[curvature_index]
    width = curvature.maximum - curvature.minimum
    for fraction in (0.1, 0.5, 0.9):
        values = list(nominal)
        values[curvature_index] = curvature.minimum + fraction * width
        candidate = tuple(values)
        if not any(
            all(math.isclose(a, b, rel_tol=0.0, abs_tol=1.0e-12) for a, b in zip(candidate, old))
            for old in starts
        ):
            starts.append(candidate)
    return starts


def fit_pdf(ROOT, pdf, data, parameters, specs, strategy: int):
    def run(fit_strategy):
        return pdf.fitTo(
            data,
            ROOT.RooFit.Save(True),
            ROOT.RooFit.Strategy(fit_strategy),
            ROOT.RooFit.Minimizer("Minuit2", "Migrad"),
            ROOT.RooFit.Offset(True),
            ROOT.RooFit.PrintLevel(-1),
            ROOT.RooFit.Warnings(False),
            ROOT.RooFit.Verbose(False),
        )

    attempts = []
    for start in fit_start_points(specs):
        for variable, value in zip(parameters, start):
            variable.setVal(value)
        result = run(strategy)
        used_strategy = strategy
        if not result or result.status() != 0 or result.covQual() < 2:
            for variable, value in zip(parameters, start):
                variable.setVal(value)
            used_strategy = 1 if strategy == 0 else strategy
            result = run(used_strategy)
        if result:
            attempts.append(
                (
                    result,
                    used_strategy,
                    tuple(variable.getVal() for variable in parameters),
                )
            )

    if not attempts:
        return None, strategy, len(fit_start_points(specs))
    valid = [
        attempt
        for attempt in attempts
        if attempt[0].status() == 0
        and attempt[0].covQual() >= 2
        and math.isfinite(float(attempt[0].minNll()))
    ]
    pool = valid or attempts
    best = min(
        pool,
        key=lambda attempt: (
            float(attempt[0].minNll())
            if math.isfinite(float(attempt[0].minNll()))
            else math.inf
        ),
    )
    for variable, value in zip(parameters, best[2]):
        variable.setVal(value)
    return best[0], best[1], len(attempts)


def minimum_bound_fraction(parameters, specs) -> float:
    distances = parameter_bound_fractions(parameters, specs)
    return min(distances.values()) if distances else math.inf


def parameter_bound_fractions(parameters, specs) -> dict[str, float]:
    distances = {}
    for variable, spec in zip(parameters, specs):
        if spec.constant:
            continue
        width = spec.maximum - spec.minimum
        distances[spec.base_name] = (
            min(variable.getVal() - spec.minimum, spec.maximum - variable.getVal())
            / width
        )
    return distances


def central_pdf_audit(ROOT, pdf, obs) -> bool:
    norm_set = ROOT.RooArgSet(obs)
    original = obs.getVal()
    try:
        for value in (250.0, 300.0, 500.0, 1000.0, 2000.0, 4000.0, 6000.0, 8000.0, 9000.0):
            obs.setVal(value)
            density = float(pdf.getVal(norm_set))
            if not math.isfinite(density) or density <= 0.0:
                return False
    finally:
        obs.setVal(original)
    return True


def rebuild_one(
    ROOT,
    source: Path,
    output: Path,
    mass: int,
    suffix: str,
    pivot_gev: float,
    strategy: int,
    boundary_threshold: float,
    atlas2_min: float,
    force: bool,
) -> list[dict[str, object]]:
    if output.exists() and not force:
        raise RuntimeError(f"output exists; use --force to replace it: {output}")

    input_file = ROOT.TFile.Open(str(source), "READ")
    if not input_file or input_file.IsZombie():
        raise RuntimeError(f"cannot open input workspace: {source}")
    win = input_file.Get("workspace")
    if not win:
        raise RuntimeError(f"missing RooWorkspace 'workspace': {source}")

    data = win.data("data")
    signal = win.pdf("signal")
    norm = win.var("roomultipdf_norm")
    obs = win.var("mllg") or win.var("Mllg")
    if not all((data, signal, norm, obs)):
        raise RuntimeError(f"missing data/signal/norm/observable in {source}")

    pdfs = []
    keepalive = []
    rows = []
    for spec in background_model_specs(mass, obs.GetName(), pivot_gev, atlas2_min):
        pdf, parameters, formula = make_pdf(ROOT, obs, spec, suffix)
        result, used_strategy, fit_attempts = fit_pdf(
            ROOT, pdf, data, parameters, spec.parameters, strategy
        )
        status = int(result.status()) if result else -999
        cov_qual = int(result.covQual()) if result else -999
        edm = float(result.edm()) if result else math.nan
        min_nll = float(result.minNll()) if result else math.nan
        bound_fractions = parameter_bound_fractions(parameters, spec.parameters)
        bound_fraction = min(bound_fractions.values()) if bound_fractions else math.inf
        corner_ok, log_min, log_max = domain_corner_audit(spec, mass, pivot_gev)
        central_ok = central_pdf_audit(ROOT, pdf, obs)
        fit_ok = status == 0 and cov_qual >= 2 and math.isfinite(edm)
        boundary_ok = bound_fraction >= boundary_threshold
        ok = fit_ok and boundary_ok and corner_ok and central_ok
        rows.append(
            {
                "workspace": str(output),
                "source": str(source),
                "mass": mass,
                "suffix": suffix,
                "model": spec.name,
                "atlas2_min": atlas2_min,
                "fit_status": status,
                "cov_qual": cov_qual,
                "edm": edm,
                "min_nll": min_nll,
                "strategy": used_strategy,
                "fit_attempts": fit_attempts,
                "parameter_values": ",".join(
                    f"{parameter.base_name}={variable.getVal():.12g}"
                    for variable, parameter in zip(parameters, spec.parameters)
                ),
                "parameter_ranges": ",".join(
                    f"{parameter.base_name}={'fixed' if parameter.constant else f'[{parameter.minimum:.12g},{parameter.maximum:.12g}]'}"
                    for parameter in spec.parameters
                ),
                "parameter_bound_fractions": ",".join(
                    f"{name}={value:.12g}" for name, value in bound_fractions.items()
                ),
                "min_bound_fraction": bound_fraction,
                "fit_ok": int(fit_ok),
                "boundary_ok": int(boundary_ok),
                "central_pdf_ok": int(central_ok),
                "domain_corners_ok": int(corner_ok),
                "domain_log_min": log_min,
                "domain_log_max": log_max,
                "formula": formula,
                "status": "ok" if ok else "fail",
            }
        )
        pdfs.append(pdf)
        keepalive.extend([pdf, *parameters, result])

    if any(row["status"] != "ok" for row in rows):
        input_file.Close()
        return rows

    category_name = f"pdf_index_{suffix}"
    category = ROOT.RooCategory(category_name, "Index of Pdf which is active")
    pdf_list = ROOT.RooArgList()
    for pdf in pdfs:
        pdf_list.add(pdf)
    multipdf = ROOT.RooMultiPdf("roomultipdf", "All Pdfs", category, pdf_list)

    wout = ROOT.RooWorkspace("workspace", "workspace")
    if wout.Import(data):
        raise RuntimeError(f"failed to import data from {source}")
    if wout.Import(signal, ROOT.RooFit.RecycleConflictNodes()):
        raise RuntimeError(f"failed to import signal from {source}")
    if wout.Import(norm):
        raise RuntimeError(f"failed to import background norm from {source}")
    if wout.Import(multipdf, ROOT.RooFit.RecycleConflictNodes()):
        raise RuntimeError(f"failed to import rebuilt background from {source}")

    output.parent.mkdir(parents=True, exist_ok=True)
    output_file = ROOT.TFile.Open(str(output), "RECREATE")
    if not output_file or output_file.IsZombie():
        raise RuntimeError(f"cannot create output workspace: {output}")
    wout.Write()
    ROOT.TNamed("background_basis", BASIS_NAME).Write()
    ROOT.TNamed("dijet_bound_policy", DIJET_BOUND_POLICY).Write()
    ROOT.TNamed("atlas2_bound_policy", ATLAS2_BOUND_POLICY).Write()
    ROOT.TParameter("double")("orthogonal_dijet_pivot_gev", pivot_gev).Write()
    ROOT.TParameter("double")("atlas2_min", atlas2_min).Write()
    output_file.Close()
    input_file.Close()
    return rows


def source_files(directory: Path, tag: str, masses: set[int] | None) -> list[tuple[int, Path]]:
    pattern = re.compile(rf"workspace{re.escape(tag)}(\d+)\.root$")
    result = []
    for path in directory.glob(f"workspace{tag}*.root"):
        match = pattern.fullmatch(path.name)
        if not match:
            continue
        mass = int(match.group(1))
        if masses is None or mass in masses:
            result.append((mass, path))
    return sorted(result)


def write_report(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0]) if rows else []
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-base",
        type=Path,
        default=DEFAULT_PRODUCTION / "shape_workspaces_v5",
    )
    parser.add_argument(
        "--output-base",
        type=Path,
        default=DEFAULT_PRODUCTION / "shape_workspaces_v6_candidate_atlas2m0p2",
    )
    parser.add_argument(
        "--year-channel",
        action="append",
        choices=tuple(YEAR_CHANNELS),
        help="Process one or more year-channel combinations; default is all four",
    )
    parser.add_argument("--masses", type=parse_masses, help="Comma-separated mass filter")
    parser.add_argument(
        "--pivot-gev",
        type=float,
        default=wb.ORTHOGONAL_DIJET_PIVOT_GEV,
    )
    parser.add_argument("--strategy", type=int, choices=(0, 1, 2), default=0)
    parser.add_argument("--boundary-threshold", type=float, default=1.0e-4)
    parser.add_argument(
        "--atlas2-min-2018e",
        type=float,
        default=DEFAULT_2018E_ATLAS2_MIN,
        help="Atlas curvature lower bound for 2018e; other year-channels retain 0.2",
    )
    parser.add_argument("--report", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    if not math.isfinite(args.pivot_gev) or args.pivot_gev <= 0:
        parser.error("--pivot-gev must be finite and positive")
    if not 0.0 <= args.boundary_threshold < 0.5:
        parser.error("--boundary-threshold must be in [0, 0.5)")
    if not math.isfinite(args.atlas2_min_2018e) or args.atlas2_min_2018e >= 1.0:
        parser.error("--atlas2-min-2018e must be finite and below the Atlas seed")

    ROOT = import_root()
    selected = args.year_channel or list(YEAR_CHANNELS)
    rows = []
    expected_masses = args.masses
    for year_channel in selected:
        _, channel, tag = YEAR_CHANNELS[year_channel]
        suffix = f"{year_channel[:4]}_{channel}"
        atlas2_min = (
            args.atlas2_min_2018e
            if year_channel == "2018e"
            else DEFAULT_ATLAS2_MIN
        )
        input_dir = args.input_base / year_channel
        output_dir = args.output_base / year_channel
        files = source_files(input_dir, tag, expected_masses)
        if not files:
            raise RuntimeError(f"no input workspaces found in {input_dir}")
        if expected_masses and {mass for mass, _ in files} != expected_masses:
            raise RuntimeError(
                f"{year_channel}: requested {sorted(expected_masses)}, "
                f"found {[mass for mass, _ in files]}"
            )
        for mass, source in files:
            output = output_dir / source.name
            result = rebuild_one(
                ROOT,
                source,
                output,
                mass,
                suffix,
                args.pivot_gev,
                args.strategy,
                args.boundary_threshold,
                atlas2_min,
                args.force,
            )
            rows.extend(result)
            print(
                f"{year_channel} {mass}: "
                + ", ".join(f"{row['model']}={row['status']}" for row in result)
            )

    report = args.report or args.output_base / "background_fit_domain_audit.tsv"
    write_report(report, rows)
    failures = [row for row in rows if row["status"] != "ok"]
    print(f"Wrote {len(rows)} model audit rows to {report}")
    print(f"Audit status: ok={len(rows) - len(failures)}, fail={len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
