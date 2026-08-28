#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
from pathlib import Path


EXTRA_HIGH_MASSES = [5500, 6000]
ORTHOGONAL_DIJET_PIVOT_GEV = 7.5

RAW_DIJET_0_SEED = 10.8
RAW_DIJET_1_SEED = -1.128
DIMENSIONLESS_DIJET_1_SEED = RAW_DIJET_1_SEED
DIMENSIONLESS_DIJET_0_SEED = RAW_DIJET_0_SEED + 2.0 * RAW_DIJET_1_SEED * math.log(13000.0)
LOW_MASS_STABLE_BOUND_POINTS = {750}
LOW_MASS_RELAXED_BOUND_POINTS = {250}
RAW_ATLAS_0_SEED = 10.0
RAW_ATLAS_1_SEED = -5.91
RAW_ATLAS_2_SEED = 1.04

# RooCBShape evaluates its power-law normalization as (n/|alpha|)^n.
# Final signal fits with n ~= 100 and |alpha| ~= 0.08 can overflow even though
# the normalized Crystal-Ball value is finite.  This expression is the same
# function evaluated as a logarithmic ratio, avoiding the large intermediate.
STABLE_CRYSTAL_BALL_FORMULA = (
    "((@3/abs(@3))*(@0-@1)/@2 > -abs(@3)) ? "
    "exp(-0.5*pow((@3/abs(@3))*(@0-@1)/@2,2)) : "
    "exp(-0.5*pow(abs(@3),2)-@4*log((@4/abs(@3)-abs(@3)"
    "-(@3/abs(@3))*(@0-@1)/@2)/(@4/abs(@3))))"
)


def bounded_window(value: float, width: float, lower: float | None = None, upper: float | None = None):
    min_value = value - width
    max_value = value + width
    if lower is not None:
        min_value = max(lower, min_value)
    if upper is not None:
        max_value = min(upper, max_value)
    return min_value, max_value


def transformed_centered_log_pair(
    p0: float,
    p1: float,
    p0_min: float,
    p0_max: float,
    p1_min: float,
    p1_max: float,
    mass: int,
):
    """Map p0 + p1*log(x) to a + b*log(x/x0), with x0=mass/13000."""
    log_x0 = math.log(float(mass) / 13000.0)
    a = p0 + p1 * log_x0
    b = p1
    a_corners = [
        x + y * log_x0
        for x in (p0_min, p0_max)
        for y in (p1_min, p1_max)
    ]
    return a, b, min(a_corners), max(a_corners), p1_min, p1_max


def transformed_log_pair_at_pivot(
    p0: float,
    p1: float,
    p0_min: float,
    p0_max: float,
    p1_min: float,
    p1_max: float,
    pivot_mass: float,
):
    """Map p0 + p1*log(x) to a + b*log(x/xp), xp=pivot_mass/13000."""
    log_xp = math.log(float(pivot_mass) / 13000.0)
    a = p0 + p1 * log_xp
    a_corners = [
        x + y * log_xp
        for x in (p0_min, p0_max)
        for y in (p1_min, p1_max)
    ]
    return a, p1, min(a_corners), max(a_corners), p1_min, p1_max


def transformed_centered_log_quad(
    p0: float,
    p1: float,
    p2: float,
    p0_min: float,
    p0_max: float,
    p1_min: float,
    p1_max: float,
    p2_min: float,
    p2_max: float,
    mass: int,
):
    """Map p0 + p1*L + p2*L^2 to a + b*z + c*z^2, z=log(x/x0)."""
    log_x0 = math.log(float(mass) / 13000.0)
    a = p0 + p1 * log_x0 + p2 * log_x0 * log_x0
    b = p1 + 2.0 * p2 * log_x0
    c = p2
    a_corners = []
    b_corners = []
    for x in (p0_min, p0_max):
        for y in (p1_min, p1_max):
            for z in (p2_min, p2_max):
                a_corners.append(x + y * log_x0 + z * log_x0 * log_x0)
                b_corners.append(y + 2.0 * z * log_x0)
    return a, b, c, min(a_corners), max(a_corners), min(b_corners), max(b_corners), p2_min, p2_max


def dimensionless_vv_seed():
    """Stable VV seed for the dimensionless observable.

    VV already uses the rescaled form in the current workspace generation path,
    so the practical seed is just the stabilized fit start point.
    """
    return 10.0, -0.61, 1.12


def dimensionless_atlas_seed(scale: float = 13000.0):
    """Approximate atlas seed after rewriting the observable as m/scale.

    This is not an exact analytic equivalence because the atlas numerator changes
    basis when the observable is rescaled, but the denominator maps cleanly.
    """
    return (
        RAW_ATLAS_0_SEED,
        RAW_ATLAS_1_SEED + RAW_ATLAS_2_SEED * math.log(scale),
        RAW_ATLAS_2_SEED,
    )


def raw_bounded_dijet_param_block(fixed: bool = False, mass: int | None = None):
    if fixed:
        return f"""  RooRealVar dijet_0("dijet_0","dijet_0",{RAW_DIJET_0_SEED:.1f});
  RooRealVar dijet_1("dijet_1","dijet_1",{RAW_DIJET_1_SEED:.3f});
"""
    dijet0_max = 22 if mass == 250 else 20
    dijet1_min = -2.7 if mass == 250 else -2.5
    return f"""  RooRealVar dijet_0("dijet_0","dijet_0",{RAW_DIJET_0_SEED:.1f},0,{dijet0_max});
  RooRealVar dijet_1("dijet_1","dijet_1",{RAW_DIJET_1_SEED:.3f},{dijet1_min},0.0);
"""


def raw_bounded_dijet3_param_block(seed0: float, seed1: float, seed2: float, fixed: bool = False, mass: int | None = None):
    if fixed:
        return f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{seed0:.6f});
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{seed1:.6f});
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{seed2:.6f});
"""
    dijet0_max = 22 if mass == 250 else 20
    dijet1_min = -3.2 if mass == 250 else -3.0
    return f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{seed0:.6f},0,{dijet0_max});
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{seed1:.6f},{dijet1_min},0.0);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{seed2:.6f},-1.0,1.0);
"""


def raw_bounded_vv_param_block(mass: int | None = None):
    vv2_max = 2.3 if mass == 250 else 2.0
    return f"""  RooRealVar vv_0("vv_0","vv_0",10);
  RooRealVar vv_1("vv_1","vv_1",3,-10,10);
  RooRealVar vv_2("vv_2","vv_2",0.5,-0.5,{vv2_max});
"""


def raw_bounded_atlas_param_block(mass: int | None = None):
    atlas2_max = 2.2 if mass == 250 else 1.8
    return f"""  RooRealVar atlas_0("atlas_0","atlas_0",10);
  RooRealVar atlas_1("atlas_1","atlas_1",-1,-12,2);
  RooRealVar atlas_2("atlas_2","atlas_2",1,0.2,{atlas2_max});
"""


def transformed_raw_denominator_pair(
    p1: float,
    p2: float,
    p1_min: float,
    p1_max: float,
    p2_min: float,
    p2_max: float,
    mass: int,
):
    """Map raw m^(p1+p2*log(m)) denominator to exp(a*z+b*z^2), z=log(m/m0)."""
    log_m0 = math.log(float(mass))
    a = p1 + 2.0 * p2 * log_m0
    b = p2
    a_corners = [
        x + 2.0 * y * log_m0
        for x in (p1_min, p1_max)
        for y in (p2_min, p2_max)
    ]
    return a, b, min(a_corners), max(a_corners), p2_min, p2_max


def rawmapped_vv_param_block(mass: int):
    vv1, vv2, vv1_min, vv1_max, vv2_min, vv2_max = transformed_raw_denominator_pair(
        3.0,
        0.5,
        -10.0,
        10.0,
        -0.5,
        2.3 if mass == 250 else 2.0,
        mass,
    )
    return f"""  RooRealVar vv_0("vv_0","vv_0",10);
  vv_0.setConstant(true);
  RooRealVar vv_1("vv_1","vv_1",{vv1:.6f},{vv1_min:.3f},{vv1_max:.3f});
  RooRealVar vv_2("vv_2","vv_2",{vv2:.6f},{vv2_min:.3f},{vv2_max:.3f});
"""


def rawmapped_atlas_param_block(mass: int, atlas2_min_override: float | None = None):
    atlas1, atlas2, atlas1_min, atlas1_max, atlas2_min, atlas2_max = transformed_raw_denominator_pair(
        -1.0,
        1.0,
        -12.0,
        2.0,
        0.2,
        2.2 if mass == 250 else 1.8,
        mass,
    )
    if atlas2_min_override is not None:
        if not math.isfinite(atlas2_min_override):
            raise ValueError("atlas2_min_override must be finite")
        if atlas2_min_override >= atlas2_max or atlas2_min_override > atlas2:
            raise ValueError(
                "atlas2_min_override must be below the Atlas seed and upper bound"
            )
        atlas2_min = atlas2_min_override
    return f"""  RooRealVar atlas_0("atlas_0","atlas_0",10);
  atlas_0.setConstant(true);
  RooRealVar atlas_1("atlas_1","atlas_1",{atlas1:.6f},{atlas1_min:.3f},{atlas1_max:.3f});
  RooRealVar atlas_2("atlas_2","atlas_2",{atlas2:.6f},{atlas2_min:.3f},{atlas2_max:.3f});
"""


def load_background_seed_table(seed_path: str | None):
    table = {}
    if not seed_path:
        return table
    path = Path(seed_path)
    if not path.exists():
        return table
    with path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            try:
                mass = int(float(parts[0]))
                model = parts[1].lower()
                values = tuple(float(v) for v in parts[2:5])
            except ValueError:
                continue
            if model in {"dijet", "dijet3", "vv", "atlas"}:
                table[(mass, model)] = values
    return table


def seeded_model_params(model: str, mass: int, seed_table: dict | None):
    if not seed_table:
        return None
    exact = seed_table.get((mass, model))
    if exact is not None:
        return exact

    points = sorted(
        (m, vals)
        for (m, mmodel), vals in seed_table.items()
        if mmodel == model
    )
    if not points:
        return None
    if mass <= points[0][0]:
        return points[0][1]
    if mass >= points[-1][0]:
        return points[-1][1]

    lower = points[0]
    upper = points[-1]
    for idx in range(len(points) - 1):
        left = points[idx]
        right = points[idx + 1]
        if left[0] <= mass <= right[0]:
            lower = left
            upper = right
            break

    m0, p0 = lower
    m1, p1 = upper
    if m0 == m1:
        return p0
    frac = (mass - m0) / float(m1 - m0)
    return tuple(p0[i] + frac * (p1[i] - p0[i]) for i in range(3))


def regularized_250_seed(model: str, mass: int, seed_table: dict | None):
    """Blend the exact 250 GeV seed toward 500 GeV for the low-edge safe test."""
    seed = seeded_model_params(model, mass, seed_table)
    if mass != 250 or model not in {"vv", "atlas"}:
        return seed
    seed_250 = seeded_model_params(model, 250, seed_table)
    seed_500 = seeded_model_params(model, 500, seed_table)
    if seed_250 is None or seed_500 is None:
        return seed
    return tuple(0.5 * (seed_250[i] + seed_500[i]) for i in range(3))


def format_vv_param_block(
    seed=None,
    mass=None,
    freeze_250_shape=True,
    centered_log=False,
    fixed_endpoint_250=False,
    narrow_endpoint_250=False,
    regularized_250=False,
    loworder_250=False,
):
    if seed:
        vv0, vv1, vv2 = seed
    else:
        vv0, vv1, vv2 = dimensionless_vv_seed()
    if narrow_endpoint_250 and mass == 250:
        # Final centered-safe rescue test: keep endpoint curvature near the
        # seed-table value instead of fixing it to 10, and suppress the
        # high-order log-curvature direction that repeatedly hit its boundary.
        vv0_min, vv0_max = bounded_window(vv0, 0.5, lower=0.0, upper=30.0)
        vv1_min = vv1 - 0.35
        vv1_max = vv1 + 1.40
        vv2_min, vv2_max = bounded_window(vv2, 0.04)
    elif regularized_250 and mass == 250:
        # Rescue test for the safe basis at the 250 GeV lower edge.  Previous
        # safe fits absorbed injected signal by driving vv_0/vv_1/vv_2 to their
        # upper edges, so keep the same analytic form but remove that high
        # endpoint-curvature escape route.
        vv0_min, vv0_max = bounded_window(vv0, 0.9, lower=0.0, upper=30.0)
        vv1_min, vv1_max = bounded_window(vv1, 0.25)
        vv2_min, vv2_max = bounded_window(vv2, 0.04)
    elif mass == 250:
        # 250 GeV needs enough VV freedom to fit injected signal toys, but the
        # old broad curvature range sent Combine to boundary minima.  Keep the
        # lower side local, but open the upper side because injected-toy
        # alternate fits kept saturating the VV upper edges.
        vv0_min = max(0.0, vv0 - 1.2)
        vv0_max = min(30.0, vv0 + 4.8)
        vv1_min = vv1 - 0.35
        vv1_max = vv1 + 1.40
        vv2_min = vv2 - 0.08
        vv2_max = vv2 + 0.20
    elif mass in LOW_MASS_RELAXED_BOUND_POINTS:
        vv0_min = max(0.0, vv0 - 4.0)
        vv0_max = min(20.0, vv0 + 4.0)
        vv1_min = vv1 - 1.5
        vv1_max = vv1 + 1.5
        vv2_min = vv2 - 0.75
        vv2_max = vv2 + 0.75
    elif mass in LOW_MASS_STABLE_BOUND_POINTS:
        vv0_min, vv0_max = bounded_window(vv0, 4.0, lower=0.0, upper=30.0)
        vv1_min, vv1_max = bounded_window(vv1, 0.6)
        vv2_min, vv2_max = bounded_window(vv2, 0.3)
    else:
        vv0_min, vv0_max = bounded_window(vv0, 4.0, lower=0.0, upper=30.0)
        vv1_min, vv1_max = bounded_window(vv1, 1.2)
        vv2_min, vv2_max = bounded_window(vv2, 0.5)
    if centered_log and mass is not None:
        vv1, vv2, vv1_min, vv1_max, vv2_min, vv2_max = transformed_centered_log_pair(
            vv1,
            vv2,
            vv1_min,
            vv1_max,
            vv2_min,
            vv2_max,
            mass,
        )
    if fixed_endpoint_250 and mass == 250:
        vv0_line = '  RooRealVar vv_0("vv_0","vv_0",10);\n  vv_0.setConstant(true);\n'
    else:
        vv0_line = f'  RooRealVar vv_0("vv_0","vv_0",{vv0:.6f},{vv0_min:.3f},{vv0_max:.3f});\n'
    if loworder_250 and mass == 250:
        vv2_line = '  RooRealVar vv_2("vv_2","vv_2",0);\n  vv_2.setConstant(true);\n'
    else:
        vv2_line = f'  RooRealVar vv_2("vv_2","vv_2",{vv2:.6f},{vv2_min:.3f},{vv2_max:.3f});\n'
    return (
        vv0_line +
        f'  RooRealVar vv_1("vv_1","vv_1",{vv1:.6f},{vv1_min:.3f},{vv1_max:.3f});\n'
        f'{vv2_line}'
    )


def format_atlas_param_block(
    seed=None,
    mass=None,
    freeze_250_shape=True,
    centered_log=False,
    fixed_endpoint_250=False,
    narrow_endpoint_250=False,
    regularized_250=False,
    loworder_250=False,
):
    if seed:
        atlas0, atlas1, atlas2 = seed
    else:
        atlas0, atlas1, atlas2 = dimensionless_atlas_seed()
    if narrow_endpoint_250 and mass == 250:
        # Pair the VV endpoint restriction with a local Atlas endpoint window
        # so VV-truth 0s toys cannot move into a broad Atlas fake-signal basin.
        atlas0_min, atlas0_max = bounded_window(atlas0, 0.4, lower=0.0, upper=30.0)
        atlas1_min, atlas1_max = bounded_window(atlas1, 0.22)
        atlas2_min, atlas2_max = bounded_window(atlas2, 0.04)
    elif regularized_250 and mass == 250:
        # Pair the VV restriction with an Atlas restriction; otherwise VV truth
        # 0s toys can move into an Atlas fake-signal minimum.
        atlas0_min, atlas0_max = bounded_window(atlas0, 0.8, lower=0.0, upper=30.0)
        atlas1_min, atlas1_max = bounded_window(atlas1, 0.22)
        atlas2_min, atlas2_max = bounded_window(atlas2, 0.08)
    elif mass == 250:
        # Keep Atlas local at 250 GeV, but do not freeze the whole shape:
        # freezing made alternate fits unable to track injected signal, while
        # broad legacy windows created fake-signal minima.
        atlas0_min, atlas0_max = bounded_window(atlas0, 0.8, lower=0.0, upper=30.0)
        atlas1_min, atlas1_max = bounded_window(atlas1, 0.22)
        atlas2_min, atlas2_max = bounded_window(atlas2, 0.10)
    elif mass in LOW_MASS_RELAXED_BOUND_POINTS:
        atlas0_min = max(0.0, atlas0 - 3.0)
        atlas0_max = min(20.0, atlas0 + 3.0)
        atlas1_min = atlas1 - 1.5
        atlas1_max = atlas1 + 1.5
        atlas2_min = atlas2 - 0.75
        atlas2_max = atlas2 + 0.75
    elif mass in LOW_MASS_STABLE_BOUND_POINTS:
        atlas0_min, atlas0_max = bounded_window(atlas0, 3.0, lower=0.0, upper=30.0)
        atlas1_min, atlas1_max = bounded_window(atlas1, 0.6)
        atlas2_min, atlas2_max = bounded_window(atlas2, 0.3)
    else:
        atlas0_min, atlas0_max = bounded_window(atlas0, 3.0, lower=0.0, upper=30.0)
        atlas1_min, atlas1_max = bounded_window(atlas1, 1.2)
        atlas2_min, atlas2_max = bounded_window(atlas2, 0.5)
    if centered_log and mass is not None:
        atlas1, atlas2, atlas1_min, atlas1_max, atlas2_min, atlas2_max = transformed_centered_log_pair(
            atlas1,
            atlas2,
            atlas1_min,
            atlas1_max,
            atlas2_min,
            atlas2_max,
            mass,
        )
    if fixed_endpoint_250 and mass == 250:
        atlas0_line = '  RooRealVar atlas_0("atlas_0","atlas_0",10);\n  atlas_0.setConstant(true);\n'
    else:
        atlas0_line = f'  RooRealVar atlas_0("atlas_0","atlas_0",{atlas0:.6f},{atlas0_min:.3f},{atlas0_max:.3f});\n'
    if loworder_250 and mass == 250:
        atlas2_line = '  RooRealVar atlas_2("atlas_2","atlas_2",0);\n  atlas_2.setConstant(true);\n'
    else:
        atlas2_line = f'  RooRealVar atlas_2("atlas_2","atlas_2",{atlas2:.6f},{atlas2_min:.3f},{atlas2_max:.3f});\n'
    if mass == 250 and freeze_250_shape and not (loworder_250 and mass == 250):
        atlas2_line += "  atlas_2.setConstant(true);\n"
    return (
        atlas0_line +
        f'  RooRealVar atlas_1("atlas_1","atlas_1",{atlas1:.6f},{atlas1_min:.3f},{atlas1_max:.3f});\n'
        f'{atlas2_line}'
    )


def dimensionless_dijet_fit_seed(seed=None, mass: int | None = None, centered_log: bool = False):
    """Dijet start point for the dimensionless m/13000 parametrization.

    The raw old-workflow Dijet seed maps analytically to the dimensionless form
    as p0' = p0 + 2*p1*log(13000), p1' = p1.  This keeps the prefit Dijet shape
    monotonic and avoids the artificial high-mass shoulder produced by the older
    hand-tuned p1 ~= -5 to -6 starts.
    """
    if seed:
        dijet0, dijet1 = seed[:2]
    else:
        dijet0, dijet1 = DIMENSIONLESS_DIJET_0_SEED, DIMENSIONLESS_DIJET_1_SEED
    if mass == 250:
        dijet0 += 0.6
        dijet1 += 0.1
    if mass in LOW_MASS_RELAXED_BOUND_POINTS:
        result = dijet0, dijet1, dijet0 - 8.0, dijet0 + 8.0, dijet1 - 0.8, dijet1 + 0.8
    else:
        result = dijet0, dijet1, dijet0 - 8.0, dijet0 + 8.0, dijet1 - 0.8, dijet1 + 0.8
    if centered_log and mass is not None:
        return transformed_centered_log_pair(*result, mass)
    return result


def build_mass_range(min_mass: int, max_mass: int, step: int, include_extra_high_masses: bool = True):
    masses = list(range(min_mass, max_mass + 1, step))
    if include_extra_high_masses:
        masses += EXTRA_HIGH_MASSES
    return masses


def write_runner(out_dir: Path, macro_paths, runner_name: str):
    runner_path = out_dir / runner_name
    runner_lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
    ]
    for macro_path in macro_paths:
        runner_lines.append(f'root -l -b -q "scripts/{macro_path.name}"')
    runner_lines.append("")
    runner_path.write_text("\n".join(runner_lines))
    runner_path.chmod(0o755)
    return runner_path


def parse_sigfit(sigfit_path: Path):
    masses = []
    params = []
    with sigfit_path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 11:
                continue
            mass = int(float(parts[0]))
            # Match MakeWorkspacesExpow17e.sh: columns 4,6,8,10,12
            n = float(parts[3])
            mean = float(parts[5])
            sigma = float(parts[7])
            alpha = float(parts[9])
            sg = float(parts[11])
            masses.append(mass)
            params.append((n, mean, sigma, alpha, sg))
    return masses, params


def parse_fixedmc_yields(yields_path: Path):
    values = {}
    with yields_path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            mass = int(float(parts[0]))
            yield_events = int(round(float(parts[1])))
            values[mass] = yield_events
    return values


def build_macro(
    year: str,
    channel: str,
    mass: int,
    params,
    data_path: str,
    workspace_mode: str = "data",
    fixedmc_truth_model: str = "dijet",
    fixedmc_events: int = 423,
    fixedmc_signal_model: str = "analysis",
    fixedmc_debug_simple: bool = False,
    fixedmc_debug_bins: int = 200,
    fixedmc_debug_multipdf: bool = False,
    fixedmc_debug_models=None,
    fixedmc_use_old_230614_settings: bool = False,
    safe_background_functions: bool = True,
    dimensionless_dijet: bool = False,
    background_basis: str = "standard",
    background_seed_table: dict | None = None,
    fixedmc_workspace_prefit: bool = True,
    orthogonal_dijet_pivot_gev: float = ORTHOGONAL_DIJET_PIVOT_GEV,
    rawmapped_atlas2_min: float | None = None,
) -> str:
    n, mean, sigma, alpha, sg = params
    # The validated orthogonal-Dijet production preset intentionally reuses
    # these fixedMC generation semantics in all year/channel categories.  The
    # legacy user-facing option remains restricted to 2018e in make_bias_setup.
    old_230614_style = fixedmc_use_old_230614_settings
    use_weighted_data = workspace_mode == "data" and "_10.root" in data_path and not old_230614_style

    if workspace_mode == "fixedmc":
        if fixedmc_debug_simple or fixedmc_debug_multipdf:
            observable_block = f"""  RooRealVar mllg("mllg","mllg",250,9000);
  mllg.setBins({fixedmc_debug_bins});
"""
        else:
            observable_block = """  RooRealVar mllg("mllg","mllg",250,9000);
  mllg.setBins(8750);
"""
        observable_name = "mllg"
        if fixedmc_truth_model not in {"dijet", "dijet3", "vv", "atlas"}:
            raise ValueError(f"Unsupported fixedMC truth model: {fixedmc_truth_model}")
        generator_map = {
            "dijet": "dijet2",
            "dijet3": "dijet3",
            "vv": "vv2",
            "atlas": "atlas2",
        }
        generator_events = 659 if old_230614_style else fixedmc_events
        data_block = (
            f'  RooDataSet *data = {generator_map[fixedmc_truth_model]}.generate'
            f'({observable_name},{generator_events});\n'
        )
        if old_230614_style:
            norm_init = 500
            norm_hi = 1000
        else:
            norm_init = fixedmc_events
            norm_hi = max(2 * fixedmc_events, fixedmc_events + 100)
    elif use_weighted_data:
        observable_block = """  RooRealVar Mllg("Mllg","Mllg",250,9000);
  RooRealVar mllg("mllg","mllg",250,9000);
  Mllg.setBins(8750);
"""
        observable_name = "Mllg"
        data_block = f"""  TFile* f = TFile::Open("{data_path}");
  TTree* tr = (TTree*)f->Get("SSBMiniTree");
  RooRealVar Weight("Weight", "Weight", 0, 10);
  RooArgSet columns{{Mllg, Weight}};
  RooDataSet *tempData = new RooDataSet("tempData", "temporary dataset", RooArgSet(mllg), RooFit::Import(*tr));
  RooDataSet *data = new RooDataSet("data","data", columns, RooFit::WeightVar("Weight"));
  for (Int_t j = 0; j < tempData->numEntries(); ++j) {{
    RooArgSet *args = (RooArgSet*)tempData->get(j);
    Float_t xx = ((RooRealVar*)args->find("mllg"))->getVal();
    Float_t myweight = 10;
    Mllg.setVal(xx);
    Weight.setVal(myweight);
    data->add(columns, myweight);
  }}
"""
        norm_init = 500
        norm_hi = 1000
    else:
        observable_block = """  RooRealVar mllg("mllg","mllg",250,9000);
  mllg.setBins(8750);
"""
        norm_init = 500
        norm_hi = 1000
        observable_name = "mllg"
        data_block = f"""  TFile* f = TFile::Open("{data_path}");
  TTree* tr = (TTree*)f->Get("SSBMiniTree");
  RooDataSet *data = new RooDataSet("data","data",tr,RooArgSet(mllg));
"""
    if fixedmc_signal_model not in {"analysis", "simplegauss"}:
        raise ValueError(f"Unsupported fixedMC signal model: {fixedmc_signal_model}")
    if fixedmc_debug_simple and workspace_mode != "fixedmc":
        raise ValueError("fixedmc_debug_simple is only supported in fixedmc mode")
    if fixedmc_debug_multipdf and workspace_mode != "fixedmc":
        raise ValueError("fixedmc_debug_multipdf is only supported in fixedmc mode")
    if fixedmc_debug_simple and fixedmc_debug_multipdf:
        raise ValueError("Use only one of fixedmc_debug_simple or fixedmc_debug_multipdf")
    if fixedmc_debug_bins <= 0:
        raise ValueError("fixedmc_debug_bins must be positive")
    canonical_models = ["dijet", "dijet3", "vv", "atlas"]
    if fixedmc_debug_models is None:
        fixedmc_debug_models = canonical_models
    else:
        fixedmc_debug_models = [model for model in canonical_models if model in fixedmc_debug_models]
    if fixedmc_debug_multipdf and fixedmc_truth_model not in fixedmc_debug_models:
        raise ValueError("fixedmc_truth_model must be included in fixedmc_debug_models")
    centered_bases = {
        "centered_safe",
        "centered_safe_fixed_endpoint",
        "centered_safe_narrow_endpoint_250",
        "dimensionless_rawmapped_250",
        "dimensionless_rawmapped_250_500",
        "dimensionless_rawmapped_fixed_endpoint",
        "dimensionless_rawmapped_fixed_endpoint_orthodijet",
        "centered_safe_loworder_250",
    }
    regularized_safe_bases = {"safe_250_regularized"}
    raw_bounded_basis = background_basis == "rawlegacy2_bounded"
    if background_basis not in {"standard", "rawlegacy2_bounded", *centered_bases, *regularized_safe_bases}:
        raise ValueError(f"Unsupported background basis: {background_basis}")
    if background_basis in {*centered_bases, *regularized_safe_bases} and (
        not safe_background_functions or not dimensionless_dijet
    ):
        raise ValueError(f"{background_basis} background basis requires safe_background_functions and dimensionless_dijet")
    if raw_bounded_basis and (safe_background_functions or dimensionless_dijet):
        raise ValueError("rawlegacy2_bounded background basis requires raw Dijet and unsafe VV/Atlas formulas")

    centered_log_basis = background_basis in centered_bases
    fixed_endpoint_250 = background_basis == "centered_safe_fixed_endpoint"
    narrow_endpoint_250 = background_basis == "centered_safe_narrow_endpoint_250"
    rawmapped_250 = background_basis == "dimensionless_rawmapped_250"
    rawmapped_250_500 = background_basis == "dimensionless_rawmapped_250_500"
    rawmapped_fixed_endpoint = background_basis in {
        "dimensionless_rawmapped_fixed_endpoint",
        "dimensionless_rawmapped_fixed_endpoint_orthodijet",
    }
    orthogonal_dijet = background_basis == "dimensionless_rawmapped_fixed_endpoint_orthodijet"
    if orthogonal_dijet and (
        not math.isfinite(orthogonal_dijet_pivot_gev)
        or orthogonal_dijet_pivot_gev <= 0
    ):
        raise ValueError("orthogonal_dijet_pivot_gev must be finite and positive")
    if rawmapped_atlas2_min is not None and not rawmapped_fixed_endpoint:
        raise ValueError(
            "rawmapped_atlas2_min requires a dimensionless rawmapped fixed-endpoint basis"
        )
    rawmapped_for_mass = (rawmapped_250 and mass == 250) or (
        rawmapped_250_500 and mass in {250, 500}
    ) or rawmapped_fixed_endpoint
    regularized_250 = background_basis == "safe_250_regularized"
    loworder_250 = background_basis == "centered_safe_loworder_250"
    dimensionless_x = f"({observable_name}/13000.)"
    centered_x0 = float(mass) / 13000.0
    dimensionless_log_expr = (
        f"log({dimensionless_x}/{centered_x0:.12g})"
        if centered_log_basis
        else f"log({dimensionless_x})"
    )
    dijet_log_expr = (
        f"log({dimensionless_x}/{orthogonal_dijet_pivot_gev / 13000.0:.12g})"
        if orthogonal_dijet
        else dimensionless_log_expr
    )
    if dimensionless_dijet:
        dijet_formula = (
            f"pow({dimensionless_x},dijet_0+dijet_1*{dijet_log_expr})"
        )
        dijet3_formula = (
            f"pow({dimensionless_x},dijet3_0+dijet3_1*{dimensionless_log_expr}+dijet3_2*pow({dimensionless_log_expr},2))"
        )
    else:
        dijet_formula = (
            f"pow({observable_name},dijet_0+dijet_1*log({observable_name}))"
        )
        dijet3_formula = (
            f"pow({observable_name},dijet3_0+dijet3_1*log({observable_name})+dijet3_2*pow(log({observable_name}),2))"
        )

    signal_block = f"""  RooRealVar n("n","n",{n});
  RooRealVar mcb("mean","mcb",{mean});
  RooRealVar scb("sigma","scb",{sigma});
  RooRealVar al("alpha","al",{alpha});
  RooRealVar sg("Gsigma","sg",{sg});
  RooRealVar mg("Gauss-mean","mg",0);
  n.setConstant(true);
  mcb.setConstant(true);
  scb.setConstant(true);
  al.setConstant(true);
  sg.setConstant(true);
  mg.setConstant(true);
  {observable_name}.setBins(2048,"cache");
  RooGenericPdf cb("cb","overflow-safe Crystal Ball","{STABLE_CRYSTAL_BALL_FORMULA}",RooArgList({observable_name},mcb,scb,al,n));
  RooGaussian gauss("gauss","gauss",{observable_name},mg,sg);
  RooFFTConvPdf signal("signal","landau (X) gauss",{observable_name},cb,gauss);

  if (scb.getVal() <= 0 || sg.getVal() <= 0) {{
    std::cerr << "Clamping sigma for mass {mass}: scb=" << scb.getVal()
              << " sg=" << sg.getVal() << std::endl;
  }}
  if (scb.getVal() <= 0) scb.setVal(1e-3);
  if (sg.getVal() <= 0) sg.setVal(1e-3);
  if (std::abs(al.getVal()) < 1e-9 || n.getVal() <= 0) {{
    throw std::runtime_error("Invalid Crystal-Ball tail parameters for mass {mass}");
  }}
  {observable_name}.setVal(mcb.getVal());
  RooArgSet signalObs({observable_name});
  const double signalProbe = signal.getVal(&signalObs);
  if (!std::isfinite(signalProbe) || signalProbe <= 0) {{
    throw std::runtime_error("Non-finite or empty signal PDF for mass {mass}");
  }}
"""
    if workspace_mode == "fixedmc" and fixedmc_signal_model == "simplegauss":
        simple_sigma = max(float(mass) * 0.03, 20.0)
        signal_block = f"""  RooRealVar sig_mean("sig_mean","sig_mean",{mass});
  RooRealVar sig_sigma("sig_sigma","sig_sigma",{simple_sigma});
  sig_mean.setConstant(true);
  sig_sigma.setConstant(true);
  RooGaussian signal("signal","debug gaussian signal",{observable_name},sig_mean,sig_sigma);
"""

    # Old-230614 compatibility is needed for rates/yields/job layout, but the
    # stabilized safe/dimensionless function basis needs its own seeds and
    # bounds.  Only use the legacy raw parameter blocks when the caller
    # explicitly requests the raw/unsafe basis.
    use_legacy_param_blocks = old_230614_style and not (safe_background_functions or dimensionless_dijet)
    use_stable_background_params = workspace_mode == "fixedmc" and not use_legacy_param_blocks

    d3_seed = seeded_model_params("dijet3", mass, background_seed_table) or seeded_model_params("dijet", mass, background_seed_table)
    if d3_seed:
        d3_0, d3_1 = d3_seed[0], d3_seed[1]
        d3_2 = d3_seed[2] if len(d3_seed) > 2 else 0.0
    else:
        d3_0 = DIMENSIONLESS_DIJET_0_SEED if dimensionless_dijet else RAW_DIJET_0_SEED
        d3_1 = DIMENSIONLESS_DIJET_1_SEED if dimensionless_dijet else RAW_DIJET_1_SEED
        d3_2 = 0.0

    if dimensionless_dijet:
        dijet_fit_params = dimensionless_dijet_fit_seed(
            seeded_model_params("dijet", mass, background_seed_table),
            mass,
            centered_log=centered_log_basis and not orthogonal_dijet,
        )
        if orthogonal_dijet:
            dijet_fit_params = transformed_log_pair_at_pivot(
                *dijet_fit_params,
                orthogonal_dijet_pivot_gev,
            )
        dijet_fit_0_seed, dijet_fit_1_seed, dijet_fit_0_min, dijet_fit_0_max, dijet_fit_1_min, dijet_fit_1_max = dijet_fit_params
        stable_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{dijet_fit_0_seed:.6f},{dijet_fit_0_min:.1f},{dijet_fit_0_max:.1f});
  RooRealVar dijet_1("dijet_1","dijet_1",{dijet_fit_1_seed:.6f},{dijet_fit_1_min:.1f},{dijet_fit_1_max:.1f});
"""
        d3_stable = (d3_0, d3_1, d3_2, -100.0, 100.0, -10.0, 10.0, -5.0, 5.0)
        if centered_log_basis:
            d3_stable = transformed_centered_log_quad(*d3_stable, mass)
        d3_0_seed, d3_1_seed, d3_2_seed, d3_0_min, d3_0_max, d3_1_min, d3_1_max, d3_2_min, d3_2_max = d3_stable
        stable_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0:.6f},-100.0,100.0);
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1:.6f},-10.0,10.0);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2:.6f},-5.0,5.0);
"""
        stable_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0_seed:.6f},{d3_0_min:.1f},{d3_0_max:.1f});
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1_seed:.6f},{d3_1_min:.1f},{d3_1_max:.1f});
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2_seed:.6f},{d3_2_min:.1f},{d3_2_max:.1f});
"""
        default_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{DIMENSIONLESS_DIJET_0_SEED:.6f},-100,100);
  RooRealVar dijet_1("dijet_1","dijet_1",{DIMENSIONLESS_DIJET_1_SEED:.6f},-10,10);
"""
        default_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{DIMENSIONLESS_DIJET_0_SEED:.6f},-100,100);
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{DIMENSIONLESS_DIJET_1_SEED:.6f},-10,10);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",0.0,-10,10);
"""
        fixed_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{DIMENSIONLESS_DIJET_0_SEED:.6f});
  RooRealVar dijet_1("dijet_1","dijet_1",{DIMENSIONLESS_DIJET_1_SEED:.6f});
"""
        fixed_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0:.6f});
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1:.6f});
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2:.6f});
"""
    else:
        stable_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{RAW_DIJET_0_SEED:.1f},5,20);
  RooRealVar dijet_1("dijet_1","dijet_1",{RAW_DIJET_1_SEED:.3f},-5,0.0);
"""
        stable_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0:.6f},5,20);
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1:.6f},-5,0.0);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2:.6f},-2.0,2.0);
"""
        default_dijet_param_block = """  RooRealVar dijet_0("dijet_0","dijet_0",10,0,100);
  RooRealVar dijet_1("dijet_1","dijet_1",-1,-10,10);
"""
        default_dijet3_param_block = """  RooRealVar dijet3_0("dijet3_0","dijet3_0",10,0,100);
  RooRealVar dijet3_1("dijet3_1","dijet3_1",-1,-10,10);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",0.0,-10,10);
"""
        fixed_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{RAW_DIJET_0_SEED:.1f});
  RooRealVar dijet_1("dijet_1","dijet_1",{RAW_DIJET_1_SEED:.3f});
"""
        fixed_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0:.6f});
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1:.6f});
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2:.6f});
"""
    if rawmapped_for_mass:
        stable_vv_param_block = rawmapped_vv_param_block(mass)
        stable_atlas_param_block = rawmapped_atlas_param_block(
            mass, rawmapped_atlas2_min
        )
        multipdf_vv_param_block = stable_vv_param_block
        multipdf_atlas_param_block = stable_atlas_param_block
    else:
        stable_vv_param_block = format_vv_param_block(
            regularized_250_seed("vv", mass, background_seed_table) if regularized_250 else seeded_model_params("vv", mass, background_seed_table),
            mass,
            centered_log=centered_log_basis,
            fixed_endpoint_250=fixed_endpoint_250,
            narrow_endpoint_250=narrow_endpoint_250,
            regularized_250=regularized_250,
            loworder_250=loworder_250,
        )
        stable_atlas_param_block = format_atlas_param_block(
            regularized_250_seed("atlas", mass, background_seed_table) if regularized_250 else seeded_model_params("atlas", mass, background_seed_table),
            mass,
            centered_log=centered_log_basis,
            fixed_endpoint_250=fixed_endpoint_250,
            narrow_endpoint_250=narrow_endpoint_250,
            regularized_250=regularized_250,
            loworder_250=loworder_250,
        )
        multipdf_vv_param_block = format_vv_param_block(
            regularized_250_seed("vv", mass, background_seed_table) if regularized_250 else seeded_model_params("vv", mass, background_seed_table),
            mass,
            freeze_250_shape=False,
            centered_log=centered_log_basis,
            fixed_endpoint_250=fixed_endpoint_250,
            narrow_endpoint_250=narrow_endpoint_250,
            regularized_250=regularized_250,
            loworder_250=loworder_250,
        )
        multipdf_atlas_param_block = format_atlas_param_block(
            regularized_250_seed("atlas", mass, background_seed_table) if regularized_250 else seeded_model_params("atlas", mass, background_seed_table),
            mass,
            freeze_250_shape=False,
            centered_log=centered_log_basis,
            fixed_endpoint_250=fixed_endpoint_250,
            narrow_endpoint_250=narrow_endpoint_250,
            regularized_250=regularized_250,
            loworder_250=loworder_250,
        )
    old_truth_uses_fixed_dijet = (
        use_legacy_param_blocks and workspace_mode == "fixedmc" and fixedmc_truth_model == "dijet"
    )
    old_truth_uses_fixed_dijet3 = (
        use_legacy_param_blocks and workspace_mode == "fixedmc" and fixedmc_truth_model == "dijet3"
    )
    old_dijet_param_block = (
        fixed_dijet_param_block
        if old_truth_uses_fixed_dijet
        else stable_dijet_param_block
        if use_stable_background_params
        else default_dijet_param_block
    )
    old_dijet3_param_block = (
        fixed_dijet3_param_block
        if old_truth_uses_fixed_dijet3
        else stable_dijet3_param_block
        if use_stable_background_params
        else default_dijet3_param_block
    )
    legacy_vv_param_block = """  RooRealVar vv_0("vv_0","vv_0",10);
  RooRealVar vv_1("vv_1","vv_1",3,-100,100);
  RooRealVar vv_2("vv_2","vv_2",0.5,-5,5);
"""
    legacy_atlas_param_block = """  RooRealVar atlas_0("atlas_0","atlas_0",10);
  RooRealVar atlas_1("atlas_1","atlas_1",-1,-100,100);
  RooRealVar atlas_2("atlas_2","atlas_2",1,-5,5);
"""
    if raw_bounded_basis:
        old_dijet_param_block = raw_bounded_dijet_param_block(fixed=old_truth_uses_fixed_dijet, mass=mass)
        old_dijet3_param_block = raw_bounded_dijet3_param_block(d3_0, d3_1, d3_2, fixed=old_truth_uses_fixed_dijet3, mass=mass)
        old_vv_param_block = raw_bounded_vv_param_block(mass=mass)
        old_atlas_param_block = raw_bounded_atlas_param_block(mass=mass)
    elif use_legacy_param_blocks and fixedmc_truth_model == "vv":
        old_vv_param_block = legacy_vv_param_block
        old_atlas_param_block = """  RooRealVar atlas_0("atlas_0","atlas_0",10);
  RooRealVar atlas_1("atlas_1","atlas_1",-1,-10,11);
  RooRealVar atlas_2("atlas_2","atlas_2",1,-5,5);
"""
    elif use_legacy_param_blocks and fixedmc_truth_model == "atlas":
        old_vv_param_block = """  RooRealVar vv_0("vv_0","vv_0",10);
  RooRealVar vv_1("vv_1","vv_1",3,-10,10);
  RooRealVar vv_2("vv_2","vv_2",0.5,-5,5);
"""
        old_atlas_param_block = legacy_atlas_param_block
    else:
        old_vv_param_block = legacy_vv_param_block
        old_atlas_param_block = legacy_atlas_param_block

    prefit_background_pdfs = workspace_mode != "fixedmc" or (
        old_230614_style and fixedmc_workspace_prefit
    )
    if rawmapped_for_mass:
        safe_vv_formula = (
            f"pow(1-{dimensionless_x},vv_0)*exp(-(vv_1*{dimensionless_log_expr}+vv_2*pow({dimensionless_log_expr},2)))"
        )
        safe_vv_args = f"RooArgSet({observable_name},vv_0,vv_1,vv_2)"
        safe_atlas_formula = (
            f"pow(1-pow({dimensionless_x},1./3.),atlas_0)*exp(-(atlas_1*{dimensionless_log_expr}+atlas_2*pow({dimensionless_log_expr},2)))"
        )
        safe_atlas_args = f"RooArgSet({observable_name},atlas_0,atlas_1,atlas_2)"
    elif loworder_250 and mass == 250:
        safe_vv_formula = f"pow(1-{dimensionless_x},vv_0)/pow({dimensionless_x},vv_1)"
        safe_vv_args = f"RooArgSet({observable_name},vv_0,vv_1)"
        safe_atlas_formula = f"pow(1-pow({dimensionless_x},1./3.),atlas_0)/pow({dimensionless_x},atlas_1)"
        safe_atlas_args = f"RooArgSet({observable_name},atlas_0,atlas_1)"
    else:
        safe_vv_formula = (
            f"pow(1-{dimensionless_x},vv_0)/pow({dimensionless_x},vv_1+vv_2*{dimensionless_log_expr})"
        )
        safe_vv_args = f"RooArgSet({observable_name},vv_0,vv_1,vv_2)"
        safe_atlas_formula = (
            f"pow(1-pow({dimensionless_x},1./3.),atlas_0)/pow({dimensionless_x},atlas_1+atlas_2*{dimensionless_log_expr})"
        )
        safe_atlas_args = f"RooArgSet({observable_name},atlas_0,atlas_1,atlas_2)"

    if fixedmc_debug_simple:
        if use_legacy_param_blocks:
            vv_formula = (
                safe_vv_formula
                if safe_background_functions
                else f"(1-{observable_name})^(vv_0)/({observable_name})^(vv_1+vv_2*log({observable_name}))"
            )
            atlas_formula = (
                safe_atlas_formula
                if safe_background_functions
                else f"pow(1-pow({observable_name},1./3.),atlas_0)/pow({observable_name},atlas_1+atlas_2*log({observable_name}))"
            )
            background_block_map = {
                "dijet": f"""{old_dijet_param_block}  RooGenericPdf background("background","background","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{old_dijet3_param_block}  RooGenericPdf background("background","background","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{old_vv_param_block}  RooGenericPdf background("background","background","{vv_formula}",{safe_vv_args});
""",
                "atlas": f"""{old_atlas_param_block}  RooGenericPdf background("background","background","{atlas_formula}",{safe_atlas_args});
""",
            }
        else:
            background_block_map = {
                "dijet": f"""{stable_dijet_param_block}  RooGenericPdf background("background","background","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{stable_dijet3_param_block}  RooGenericPdf background("background","background","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{stable_vv_param_block}
  RooGenericPdf background("background","background","{safe_vv_formula}",{safe_vv_args});
""",
                "atlas": f"""{stable_atlas_param_block}
  RooGenericPdf background("background","background","{safe_atlas_formula}",{safe_atlas_args});
""",
            }
        background_block = background_block_map[fixedmc_truth_model]
        generator_events = 659 if old_230614_style else fixedmc_events
        data_block = f'  RooDataSet *data = background.generate({observable_name},{generator_events});\n'
        simple_prefit_block = "  background.fitTo(*data);\n" if prefit_background_pdfs else ""
        fit_and_import_block = f"""{simple_prefit_block}  RooRealVar background_norm("background_norm","Number of background events",{norm_init},0,{norm_hi});

  TFile *fout = new TFile("workspace{year}{channel}{mass}.root","RECREATE");
  RooWorkspace wout("workspace","workspace");
  data->SetName("data");
  wout.import(*data);
  wout.import(background_norm);
  wout.import(background);
  wout.import(signal);
  wout.Write();
"""
    else:
        if use_legacy_param_blocks:
            vv_param_block = old_vv_param_block
            atlas_param_block = old_atlas_param_block
        elif fixedmc_debug_multipdf:
            vv_param_block = multipdf_vv_param_block
            atlas_param_block = multipdf_atlas_param_block
        elif use_stable_background_params:
            vv_param_block = stable_vv_param_block
            atlas_param_block = stable_atlas_param_block
        else:
            vv_param_block = """  RooRealVar vv_0("vv_0","vv_0",10,0,20);
  RooRealVar vv_1("vv_1","vv_1",3,-10,10);
  RooRealVar vv_2("vv_2","vv_2",0.5,-5,5);
"""
            atlas_param_block = """  RooRealVar atlas_0("atlas_0","atlas_0",3,0,10);
  RooRealVar atlas_1("atlas_1","atlas_1",1,0,10);
  RooRealVar atlas_2("atlas_2","atlas_2",0,-5,5);
"""
        if use_legacy_param_blocks:
            vv_formula = (
                safe_vv_formula
                if safe_background_functions
                else f"(1-{observable_name})^(vv_0)/({observable_name})^(vv_1+vv_2*log({observable_name}))"
            )
            atlas_formula = (
                safe_atlas_formula
                if safe_background_functions
                else f"pow(1-pow({observable_name},1./3.),atlas_0)/pow({observable_name},atlas_1+atlas_2*log({observable_name}))"
            )
            pdf_defs = {
                "dijet": f"""{old_dijet_param_block}  RooGenericPdf dijet2("dijet2","dijet2","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{old_dijet3_param_block}  RooGenericPdf dijet3("dijet3","dijet3","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{vv_param_block}
  RooGenericPdf vv2("vv2","vv2","{vv_formula}",RooArgSet({observable_name},vv_0,vv_1,vv_2));
""",
                "atlas": f"""{atlas_param_block}
  RooGenericPdf atlas2("atlas2","atlas2","{atlas_formula}",RooArgSet({observable_name},atlas_0,atlas_1,atlas_2));
""",
            }
        else:
            pdf_defs = {
                "dijet": f"""{stable_dijet_param_block if use_stable_background_params else default_dijet_param_block}  RooGenericPdf dijet2("dijet2","dijet2","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{stable_dijet3_param_block if use_stable_background_params else default_dijet3_param_block}  RooGenericPdf dijet3("dijet3","dijet3","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{vv_param_block}
  RooGenericPdf vv2("vv2","vv2","{safe_vv_formula}",{safe_vv_args});
""",
                "atlas": f"""{atlas_param_block}
  RooGenericPdf atlas2("atlas2","atlas2","{safe_atlas_formula}",{safe_atlas_args});
""",
            }
        background_block = "\n".join(pdf_defs[model] for model in fixedmc_debug_models)
        fit_lines = []
        add_lines = []
        for model in fixedmc_debug_models:
            pdf_name = {"dijet": "dijet2", "dijet3": "dijet3", "vv": "vv2", "atlas": "atlas2"}[model]
            if prefit_background_pdfs:
                fit_lines.append(f"  {pdf_name}.fitTo(*data);")
            add_lines.append(f"  mypdfs.add({pdf_name});")
        fit_lines_block = "\n".join(fit_lines)
        add_lines_block = "\n".join(add_lines)
        fit_and_import_block = f"""{fit_lines_block}
  RooCategory cat("pdf_index","Index of Pdf which is active");
  RooArgList mypdfs;
{add_lines_block}
  RooMultiPdf multipdf("roomultipdf","All Pdfs",cat,mypdfs);
  RooRealVar norm("roomultipdf_norm","Number of background events",{norm_init},0,{norm_hi});

  TFile *fout = new TFile("workspace{year}{channel}{mass}.root","RECREATE");
  RooWorkspace wout("workspace","workspace");
  data->SetName("data");
  wout.import(*data);
  wout.import(cat);
  wout.import(norm);
  wout.import(multipdf);
  wout.import(signal);
  wout.Write();
"""

    return f"""#include "TFile.h"
#include "TTree.h"
#include "TSystem.h"
#include <cmath>
#include <iostream>
#include <stdexcept>
#include "RooAbsPdf.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooCBShape.h"
#include "RooCategory.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooGaussian.h"
#include "RooGenericPdf.h"
#if __has_include("HiggsAnalysis/CombinedLimit/interface/RooMultiPdf.h")
#include "HiggsAnalysis/CombinedLimit/interface/RooMultiPdf.h"
#elif __has_include("HiggsAnalysis/CombinedLimit/interface/RooMultiPdfCombine.h")
#include "HiggsAnalysis/CombinedLimit/interface/RooMultiPdfCombine.h"
#else
#include "RooMultiPdf.h"
#endif
#include "RooRealVar.h"
#include "RooWorkspace.h"

void makeRooMultiPdfWorkspace_{year}{channel}{mass}(){{
  gSystem->Load("libHiggsAnalysisCombinedLimit.so");
{observable_block}
{background_block}

{data_block}

{signal_block}
{fit_and_import_block}
}}
"""


def main():
    parser = argparse.ArgumentParser(description="Build RooMultiPdf workspace macros for bias study.")
    parser.add_argument("--year", default="17", help="Year (default: 17)")
    parser.add_argument("--channel", default="Estar", help="Channel (Estar or Mustar)")
    parser.add_argument(
        "--sigfit",
        default=(
            "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SignalFit/"
            "230220mllg17EstarfitResult.txt"
        ),
        help="Signal-fit parameter file",
    )
    parser.add_argument(
        "--data",
        default=(
            "/u/user/yulee/llgm/CMSSW_10_6_27/src/dataset/"
            "tuneP_Data_DoubleEG2017.root"
        ),
        help="Data SR ROOT file with SSBMiniTree",
    )
    parser.add_argument(
        "--workspace-mode",
        choices=["data", "fixedmc"],
        default="data",
        help="Build workspaces from SR data or from internally generated fixed-MC pseudo-data",
    )
    parser.add_argument(
        "--fixedmc-truth-model",
        choices=["dijet", "dijet3", "vv", "atlas"],
        default="dijet",
        help="Truth model used to generate the workspace pseudo-data in fixedmc mode",
    )
    parser.add_argument(
        "--fixedmc-events",
        type=int,
        default=423,
        help="Number of pseudo-events to generate in fixedmc mode",
    )
    parser.add_argument(
        "--out-dir",
        default="workspaces_17e",
        help="Output directory for macros",
    )
    parser.add_argument(
        "--runner",
        default="make_workspaces.sh",
        help="Output shell script to run ROOT macros",
    )
    parser.add_argument("--min-mass", type=int, default=250, help="Minimum mass")
    parser.add_argument("--max-mass", type=int, default=5000, help="Maximum mass")
    parser.add_argument("--step", type=int, default=250, help="Mass step")
    parser.add_argument(
        "--fixedmc-skip-workspace-prefit",
        dest="fixedmc_workspace_prefit",
        action="store_false",
        help="In fixedMC old-study mode, import background seed parameters without the workspace-level fitTo(data) prefit",
    )
    parser.add_argument(
        "--safe-background-functions",
        action="store_true",
        help="Use numerically safe scaled VV/Atlas formulas",
    )
    parser.add_argument(
        "--unsafe-background-functions",
        action="store_false",
        dest="safe_background_functions",
        help="Use the original raw VV/Atlas formulas",
    )
    parser.add_argument(
        "--dimensionless-dijet",
        action="store_true",
        help="Use m/13000 in the Dijet formula",
    )
    parser.add_argument(
        "--raw-dijet",
        action="store_false",
        dest="dimensionless_dijet",
        help="Use the old raw Dijet formula",
    )
    parser.add_argument(
        "--background-basis",
        choices=[
            "standard",
            "centered_safe",
            "centered_safe_fixed_endpoint",
            "centered_safe_narrow_endpoint_250",
            "dimensionless_rawmapped_250",
            "dimensionless_rawmapped_250_500",
            "dimensionless_rawmapped_fixed_endpoint",
            "dimensionless_rawmapped_fixed_endpoint_orthodijet",
            "centered_safe_loworder_250",
            "safe_250_regularized",
            "rawlegacy2_bounded",
        ],
        default="standard",
        help="Background parameter basis. centered_safe centers exponent logs at x0=mass/13000; centered_safe_fixed_endpoint also fixes VV/Atlas endpoint powers to 10 at 250 GeV; centered_safe_narrow_endpoint_250 keeps VV/Atlas endpoint powers narrowly floating around seed-table values and tightens the log-curvature term at 250 GeV; dimensionless_rawmapped_250 maps the rawbounded denominator deformation to a dimensionless z=log(m/m0) exponential at 250 GeV; dimensionless_rawmapped_250_500 applies the same mapping at 250 and 500 GeV; dimensionless_rawmapped_fixed_endpoint applies it at every mass with VV/Atlas endpoint powers fixed to 10; dimensionless_rawmapped_fixed_endpoint_orthodijet keeps that model and re-pivots only Dijet at a configurable decorrelation scale (7.5 GeV by default); centered_safe_loworder_250 removes the VV/Atlas log-slope term at 250 GeV; safe_250_regularized keeps the safe formulas but uses 250/500-blended VV/Atlas seeds and narrow 250 bounds; rawlegacy2_bounded uses raw legacy formulas with finite bounds.",
    )
    parser.add_argument(
        "--orthogonal-dijet-pivot-gev",
        type=float,
        default=ORTHOGONAL_DIJET_PIVOT_GEV,
        help="Dijet logarithm pivot in GeV for the orthodijet basis; default 7.5 is the validated nominal",
    )
    parser.add_argument(
        "--rawmapped-atlas2-min",
        type=float,
        help="Diagnostic override for the Atlas curvature lower bound in a rawmapped fixed-endpoint basis",
    )
    parser.set_defaults(fixedmc_workspace_prefit=True)
    parser.set_defaults(safe_background_functions=True, dimensionless_dijet=False)
    args = parser.parse_args()
    if not math.isfinite(args.orthogonal_dijet_pivot_gev) or args.orthogonal_dijet_pivot_gev <= 0:
        parser.error("--orthogonal-dijet-pivot-gev must be finite and positive")
    if args.rawmapped_atlas2_min is not None and not math.isfinite(args.rawmapped_atlas2_min):
        parser.error("--rawmapped-atlas2-min must be finite")
    if args.background_basis in {"centered_safe", "centered_safe_fixed_endpoint", "centered_safe_narrow_endpoint_250", "dimensionless_rawmapped_250", "dimensionless_rawmapped_250_500", "dimensionless_rawmapped_fixed_endpoint", "dimensionless_rawmapped_fixed_endpoint_orthodijet", "centered_safe_loworder_250", "safe_250_regularized"} and (
        not args.safe_background_functions or not args.dimensionless_dijet
    ):
        parser.error(f"--background-basis {args.background_basis} requires --safe-background-functions and --dimensionless-dijet")
    if args.background_basis == "rawlegacy2_bounded" and (
        args.safe_background_functions or args.dimensionless_dijet
    ):
        parser.error("--background-basis rawlegacy2_bounded requires --unsafe-background-functions and --raw-dijet")

    sigfit_path = Path(args.sigfit)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_script = out_dir / "scripts"
    out_script.mkdir(parents=True, exist_ok=True)

    masses, params = parse_sigfit(sigfit_path)
    available = dict(zip(masses, params))

    count = 0
    macro_paths = []
    mass_range = build_mass_range(args.min_mass, args.max_mass, args.step)
    for mass in mass_range:
        if mass not in available:
            continue
        macro = build_macro(
            args.year,
            args.channel,
            mass,
            available[mass],
            args.data,
            workspace_mode=args.workspace_mode,
            fixedmc_truth_model=args.fixedmc_truth_model,
            fixedmc_events=args.fixedmc_events,
            safe_background_functions=args.safe_background_functions,
            dimensionless_dijet=args.dimensionless_dijet,
            background_basis=args.background_basis,
            fixedmc_workspace_prefit=args.fixedmc_workspace_prefit,
            orthogonal_dijet_pivot_gev=args.orthogonal_dijet_pivot_gev,
            rawmapped_atlas2_min=args.rawmapped_atlas2_min,
        )
        out_path = out_dir / f"scripts/makeRooMultiPdfWorkspace_{args.year}{args.channel}{mass}.C"
        out_path.write_text(macro)
        macro_paths.append(out_path)
        count += 1

    runner_path = write_runner(out_dir, macro_paths, args.runner)

    print(f"Wrote {count} workspace macros to {out_dir}")
    print(f"Wrote runner script to {runner_path}")


if __name__ == "__main__":
    main()
