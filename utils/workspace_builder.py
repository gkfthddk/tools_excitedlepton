#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
from pathlib import Path


EXTRA_HIGH_MASSES = [5500, 6000]

RAW_DIJET_0_SEED = 10.8
RAW_DIJET_1_SEED = -1.128
DIMENSIONLESS_DIJET_1_SEED = RAW_DIJET_1_SEED
DIMENSIONLESS_DIJET_0_SEED = RAW_DIJET_0_SEED + 2.0 * RAW_DIJET_1_SEED * math.log(13000.0)
RAW_ATLAS_0_SEED = 10.0
RAW_ATLAS_1_SEED = -5.91
RAW_ATLAS_2_SEED = 1.04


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


def format_vv_param_block(seed=None):
    if seed:
        vv0, vv1, vv2 = seed
    else:
        vv0, vv1, vv2 = dimensionless_vv_seed()
    return (
        f'  RooRealVar vv_0("vv_0","vv_0",{vv0:.6f},0,20);\n'
        f'  RooRealVar vv_1("vv_1","vv_1",{vv1:.6f},-10,10);\n'
        f'  RooRealVar vv_2("vv_2","vv_2",{vv2:.6f},-5,5);\n'
    )


def format_atlas_param_block(seed=None):
    if seed:
        atlas0, atlas1, atlas2 = seed
    else:
        atlas0, atlas1, atlas2 = dimensionless_atlas_seed()
    return (
        f'  RooRealVar atlas_0("atlas_0","atlas_0",{atlas0:.6f},0,20);\n'
        f'  RooRealVar atlas_1("atlas_1","atlas_1",{atlas1:.6f},-10,10);\n'
        f'  RooRealVar atlas_2("atlas_2","atlas_2",{atlas2:.6f},-5,5);\n'
    )


def dimensionless_dijet_fit_seed(seed=None):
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
    return dijet0, dijet1, -100.0, 100.0, -10.0, 10.0


def build_mass_range(min_mass: int, max_mass: int, step: int):
    return list(range(min_mass, max_mass + 1, step)) + EXTRA_HIGH_MASSES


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
    background_seed_table: dict | None = None,
) -> str:
    n, mean, sigma, alpha, sg = params
    old_230614_style = (
        fixedmc_use_old_230614_settings
        and year == "18"
        and channel == "Estar"
    )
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

    if dimensionless_dijet:
        dijet_formula = (
            f"pow(({observable_name}/13000.),dijet_0+dijet_1*log(({observable_name}/13000.)))"
        )
        dijet3_formula = (
            f"pow(({observable_name}/13000.),dijet3_0+dijet3_1*log(({observable_name}/13000.))+dijet3_2*pow(log(({observable_name}/13000.)),2))"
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
  RooCBShape cb("cb","cb", {observable_name}, mcb, scb, al, n);
  RooGaussian gauss("gauss","gauss",{observable_name},mg,sg);
  RooFFTConvPdf signal("signal","landau (X) gauss",{observable_name},cb,gauss);

  if (scb.getVal() <= 0 || sg.getVal() <= 0) {{
    std::cerr << "Clamping sigma for mass {mass}: scb=" << scb.getVal()
              << " sg=" << sg.getVal() << std::endl;
  }}
  if (scb.getVal() <= 0) scb.setVal(1e-3);
  if (sg.getVal() <= 0) sg.setVal(1e-3);
"""
    if workspace_mode == "fixedmc" and fixedmc_signal_model == "simplegauss":
        simple_sigma = max(float(mass) * 0.03, 20.0)
        signal_block = f"""  RooRealVar sig_mean("sig_mean","sig_mean",{mass});
  RooRealVar sig_sigma("sig_sigma","sig_sigma",{simple_sigma});
  sig_mean.setConstant(true);
  sig_sigma.setConstant(true);
  RooGaussian signal("signal","debug gaussian signal",{observable_name},sig_mean,sig_sigma);
"""

    use_stable_background_params = workspace_mode == "fixedmc"

    d3_seed = seeded_model_params("dijet3", mass, background_seed_table) or seeded_model_params("dijet", mass, background_seed_table)
    if d3_seed:
        d3_0, d3_1 = d3_seed[0], d3_seed[1]
        d3_2 = d3_seed[2] if len(d3_seed) > 2 else 0.0
    else:
        d3_0 = DIMENSIONLESS_DIJET_0_SEED if dimensionless_dijet else RAW_DIJET_0_SEED
        d3_1 = DIMENSIONLESS_DIJET_1_SEED if dimensionless_dijet else RAW_DIJET_1_SEED
        d3_2 = 0.0

    if dimensionless_dijet:
        dijet_fit_0_seed, dijet_fit_1_seed, dijet_fit_0_min, dijet_fit_0_max, dijet_fit_1_min, dijet_fit_1_max = dimensionless_dijet_fit_seed(seeded_model_params("dijet", mass, background_seed_table))
        stable_dijet_param_block = f"""  RooRealVar dijet_0("dijet_0","dijet_0",{dijet_fit_0_seed:.6f},{dijet_fit_0_min:.1f},{dijet_fit_0_max:.1f});
  RooRealVar dijet_1("dijet_1","dijet_1",{dijet_fit_1_seed:.6f},{dijet_fit_1_min:.1f},{dijet_fit_1_max:.1f});
"""
        stable_dijet3_param_block = f"""  RooRealVar dijet3_0("dijet3_0","dijet3_0",{d3_0:.6f},-100.0,100.0);
  RooRealVar dijet3_1("dijet3_1","dijet3_1",{d3_1:.6f},-10.0,10.0);
  RooRealVar dijet3_2("dijet3_2","dijet3_2",{d3_2:.6f},-5.0,5.0);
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
    stable_vv_param_block = format_vv_param_block(seeded_model_params("vv", mass, background_seed_table))
    stable_atlas_param_block = format_atlas_param_block(seeded_model_params("atlas", mass, background_seed_table))
    old_truth_uses_fixed_dijet = old_230614_style and fixedmc_truth_model == "dijet"
    old_truth_uses_fixed_dijet3 = old_230614_style and fixedmc_truth_model == "dijet3"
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
    if old_230614_style and fixedmc_truth_model == "vv":
        old_vv_param_block = stable_vv_param_block
        old_atlas_param_block = stable_atlas_param_block if use_stable_background_params else """  RooRealVar atlas_0("atlas_0","atlas_0",10);
  RooRealVar atlas_1("atlas_1","atlas_1",-1,-10,11);
  RooRealVar atlas_2("atlas_2","atlas_2",1,-5,5);
"""
    elif old_230614_style and fixedmc_truth_model == "atlas":
        old_vv_param_block = stable_vv_param_block if use_stable_background_params else """  RooRealVar vv_0("vv_0","vv_0",10);
  RooRealVar vv_1("vv_1","vv_1",3,-10,10);
  RooRealVar vv_2("vv_2","vv_2",0.5,-5,5);
"""
        old_atlas_param_block = stable_atlas_param_block
    else:
        old_vv_param_block = stable_vv_param_block if use_stable_background_params else """  RooRealVar vv_0("vv_0","vv_0",10);
  RooRealVar vv_1("vv_1","vv_1",3,-100,100);
  RooRealVar vv_2("vv_2","vv_2",0.5,-5,5);
"""
        old_atlas_param_block = stable_atlas_param_block if use_stable_background_params else """  RooRealVar atlas_0("atlas_0","atlas_0",10);
  RooRealVar atlas_1("atlas_1","atlas_1",-1,-100,100);
  RooRealVar atlas_2("atlas_2","atlas_2",1,-5,5);
"""

    prefit_background_pdfs = workspace_mode != "fixedmc"

    if fixedmc_debug_simple:
        if old_230614_style:
            vv_formula = (
                f"pow(1-({observable_name}/13000.),vv_0)/pow(({observable_name}/13000.),vv_1+vv_2*log(({observable_name}/13000.)))"
                if safe_background_functions
                else f"(1-{observable_name})^(vv_0)/({observable_name})^(vv_1+vv_2*log({observable_name}))"
            )
            atlas_formula = (
                f"pow(1-pow(({observable_name}/13000.),1./3.),atlas_0)/pow(({observable_name}/13000.),atlas_1+atlas_2*log(({observable_name}/13000.)))"
                if safe_background_functions
                else f"pow(1-pow({observable_name},1./3.),atlas_0)/pow({observable_name},atlas_1+atlas_2*log({observable_name}))"
            )
            background_block_map = {
                "dijet": f"""{old_dijet_param_block}  RooGenericPdf background("background","background","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{old_dijet3_param_block}  RooGenericPdf background("background","background","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{old_vv_param_block}  RooGenericPdf background("background","background","{vv_formula}",RooArgSet({observable_name},vv_0,vv_1,vv_2));
""",
                "atlas": f"""{old_atlas_param_block}  RooGenericPdf background("background","background","{atlas_formula}",RooArgSet({observable_name},atlas_0,atlas_1,atlas_2));
""",
            }
        else:
            background_block_map = {
                "dijet": f"""{stable_dijet_param_block}  RooGenericPdf background("background","background","{dijet_formula}",RooArgSet({observable_name},dijet_0,dijet_1));
""",
                "dijet3": f"""{stable_dijet3_param_block}  RooGenericPdf background("background","background","{dijet3_formula}",RooArgSet({observable_name},dijet3_0,dijet3_1,dijet3_2));
""",
                "vv": f"""{stable_vv_param_block}
  RooGenericPdf background("background","background","pow(1-({observable_name}/13000.),vv_0)/pow(({observable_name}/13000.),vv_1+vv_2*log(({observable_name}/13000.)))",RooArgSet({observable_name},vv_0,vv_1,vv_2));
""",
                "atlas": f"""{stable_atlas_param_block}
  RooGenericPdf background("background","background","pow(1-pow(({observable_name}/13000.),1./3.),atlas_0)/pow(({observable_name}/13000.),atlas_1+atlas_2*log(({observable_name}/13000.)))",RooArgSet({observable_name},atlas_0,atlas_1,atlas_2));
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
        if old_230614_style:
            vv_param_block = old_vv_param_block
            atlas_param_block = old_atlas_param_block
        elif fixedmc_debug_multipdf or use_stable_background_params:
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
        if old_230614_style:
            vv_formula = (
                f"pow(1-({observable_name}/13000.),vv_0)/pow(({observable_name}/13000.),vv_1+vv_2*log(({observable_name}/13000.)))"
                if safe_background_functions
                else f"(1-{observable_name})^(vv_0)/({observable_name})^(vv_1+vv_2*log({observable_name}))"
            )
            atlas_formula = (
                f"pow(1-pow(({observable_name}/13000.),1./3.),atlas_0)/pow(({observable_name}/13000.),atlas_1+atlas_2*log(({observable_name}/13000.)))"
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
  RooGenericPdf vv2("vv2","vv2","pow(1-({observable_name}/13000.),vv_0)/pow(({observable_name}/13000.),vv_1+vv_2*log(({observable_name}/13000.)))",RooArgSet({observable_name},vv_0,vv_1,vv_2));
""",
                "atlas": f"""{atlas_param_block}
  RooGenericPdf atlas2("atlas2","atlas2","pow(1-pow(({observable_name}/13000.),1./3.),atlas_0)/pow(({observable_name}/13000.),atlas_1+atlas_2*log(({observable_name}/13000.)))",RooArgSet({observable_name},atlas_0,atlas_1,atlas_2));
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
#include <iostream>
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
    args = parser.parse_args()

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
