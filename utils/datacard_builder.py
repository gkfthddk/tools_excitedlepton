#!/usr/bin/env python3
"""Generate bias-study datacards (bias-shapes-Mllg-<mass>.txt) for GenerateOnly/FitDiagnostics."""
import argparse
import hashlib
from pathlib import Path


EXTRA_HIGH_MASSES = [5500, 6000]
MODEL_LABELS = {"dijet": "Dijet", "dijet3": "Dijet3", "vv": "VV", "atlas": "Atlas"}
DEFAULT_MODELS = ["dijet", "vv", "atlas"]
SUPPORTED_MODELS = ["dijet", "dijet3", "vv", "atlas"]
TOY_SEED_MODES = ("fixed", "per-job")
FITDIAG_COMMON_ARGS = (
    "--cminPreFit 1 "
    "--robustFit 0 "
    "--cminFallbackAlgo Minuit2,Simplex,0:0.1 "
    "--X-rtd MINIMIZER_freezeDisassociatedParams"
)


def fitdiag_rmax_for_mass(mass: int) -> int:
    if mass <= 250:
        return 15
    if mass <= 750:
        return 5
    return 10


def derive_toy_seed(
    base_seed: int,
    tag: str,
    model: str,
    mass: int,
    expect_signal: int,
    mode: str = "fixed",
) -> int:
    """Return a reproducible Combine seed for one toy-generation job."""
    if base_seed <= 0:
        raise ValueError("base_seed must be positive")
    if mode not in TOY_SEED_MODES:
        raise ValueError(f"toy seed mode must be one of {TOY_SEED_MODES}")
    if mode == "fixed":
        return base_seed

    payload = f"{base_seed}:{tag}:{model}:{mass}:{expect_signal}".encode("ascii")
    digest = hashlib.sha256(payload).digest()
    return 1 + int.from_bytes(digest[:8], "big") % 900_000_000


FITDIAG_ENVELOPE_ARGS = FITDIAG_COMMON_ARGS.replace(
    " --X-rtd MINIMIZER_freezeDisassociatedParams", ""
)
XSEC_LO_PB_BY_MASS = {
    250: 2.40e-2,
    500: 1.36e-2,
    750: 8.61e-3,
    1000: 5.38e-3,
    1250: 3.40e-3,
    1500: 2.12e-3,
    1750: 1.33e-3,
    2000: 8.40e-4,
    2250: 5.30e-4,
    2500: 3.40e-4,
    2750: 2.10e-4,
    3000: 1.381e-4,
    3250: 9.003e-5,
    3500: 5.815e-5,
    3750: 3.803e-5,
    4000: 2.58e-5,
    4250: 1.65e-5,
    4500: 1.09e-5,
    4750: 7.23e-6,
    5000: 4.69e-6,
    5500: 2.02e-6,
    6000: 8.46e-7,
}
KFACTOR_BY_MASS = {
    250: 1.285,
    500: 1.284,
    750: 1.277,
    1000: 1.270,
    1250: 1.264,
    1500: 1.259,
    1750: 1.256,
    2000: 1.255,
    2250: 1.256,
    2500: 1.260,
    2750: 1.266,
    3000: 1.275,
    3250: 1.285,
    3500: 1.297,
    3750: 1.310,
    4000: 1.324,
    4250: 1.340,
    4500: 1.356,
    4750: 1.372,
    5000: 1.389,
    5500: 1.471,
    6000: 1.505,
}
MANUAL_RATE_PDF_OVERRIDES = {
    "2017e": {
        5500: (20.1, 1.01),
        6000: (20.2, 1.01),
    },
    "2017m": {
        5500: (24.82, 1.01),
        6000: (24.56, 1.01),
    },
    "2018e": {
        5500: (29.71, 1.01),
        6000: (28.92, 1.01),
    },
    "2018m": {
        5500: (35.57, 1.01),
        6000: (35.85, 1.01),
    },
}


def build_mass_range(min_mass: int, max_mass: int, step: int, include_extra_high_masses: bool = True):
    masses = list(range(min_mass, max_mass + 1, step))
    if include_extra_high_masses:
        masses += EXTRA_HIGH_MASSES
    return masses


def write_executable(path: Path, content: str):
    path.write_text(content)
    path.chmod(0o755)


def normalize_model_list(models, default=None):
    if models is None:
        models = default or DEFAULT_MODELS
    seen = set()
    normalized = []
    for model in models:
        if model in SUPPORTED_MODELS and model not in seen:
            normalized.append(model)
            seen.add(model)
    return normalized


def write_helper_scripts(
    out_dir: Path,
    tag: str,
    masses,
    cards_subdir: str,
    num_toys: int = 100,
    simple_background_model=None,
    debug_truth_model=None,
    debug_rmin_zero: bool = False,
    debug_multipdf_models=None,
    debug_no_envelope: bool = False,
    truth_only_model=None,
    truth_only_multipdf_models=None,
    zero_rmin_for_zero_inj: bool = False,
    m2000_dijet_strategy: int = 0,
    toy_seed: int = 123456,
    toy_seed_mode: str = "fixed",
):
    condor_logs_dir = out_dir / "condor_logs"
    condor_logs_dir.mkdir(parents=True, exist_ok=True)

    write_executable(
        out_dir / "run_toys.sh",
        build_exegen_script(tag, masses, cards_subdir, num_toys, simple_background_model, debug_truth_model, debug_multipdf_models, truth_only_model, truth_only_multipdf_models, toy_seed, toy_seed_mode),
    )
    write_executable(
        out_dir / "run_toys_job.sh",
        build_condor_job_script(cards_subdir, num_toys, simple_background_model, truth_only_model, truth_only_multipdf_models, toy_seed),
    )
    (out_dir / "toy_jobs.txt").write_text(build_condor_jobs(tag, masses, simple_background_model, debug_truth_model, debug_multipdf_models, truth_only_model, truth_only_multipdf_models, toy_seed, toy_seed_mode))
    (out_dir / "toy.sub").write_text(build_condor_submit(out_dir.resolve()))

    write_executable(
        out_dir / "run_fitdiag.sh",
        build_fitdiag_script(
            tag,
            masses,
            cards_subdir,
            num_toys,
            simple_background_model,
            debug_truth_model,
            debug_rmin_zero,
            debug_multipdf_models,
            debug_no_envelope,
            truth_only_model,
            truth_only_multipdf_models,
            zero_rmin_for_zero_inj,
            toy_seed,
            toy_seed_mode,
        ),
    )
    write_executable(
        out_dir / "run_fitdiag_job.sh",
        build_fitdiag_condor_job_script(
            cards_subdir,
            num_toys=num_toys,
            simple_background_model=simple_background_model,
            debug_rmin_zero=debug_rmin_zero,
            zero_rmin_for_zero_inj=zero_rmin_for_zero_inj,
            m2000_dijet_strategy=m2000_dijet_strategy,
            toy_seed=toy_seed,
        ),
    )
    (out_dir / "fitdiag_jobs.txt").write_text(
        build_fitdiag_jobs(
            tag,
            masses,
            simple_background_model,
            debug_truth_model,
            debug_multipdf_models,
            debug_no_envelope,
            truth_only_model,
            truth_only_multipdf_models,
            toy_seed,
            toy_seed_mode,
        )
    )
    (out_dir / "fitdiag.sub").write_text(build_fitdiag_condor_submit(out_dir.resolve()))

    write_executable(out_dir / "makelist.sh", build_makelist_script(tag, simple_background_model, debug_truth_model, truth_only_model))
    write_executable(out_dir / "make_pull_hists.sh", build_drawrexe_script(tag, simple_background_model, debug_truth_model, truth_only_model))
    write_executable(out_dir / "plot_median_pull.sh", build_medianpull_script(tag, simple_background_model, debug_truth_model, truth_only_model))


def parse_sigseleff(sig_path: Path):
    values = {}
    with sig_path.open() as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 6:
                continue
            mass = int(float(parts[0]))
            rate = float(parts[4])
            pdf = float(parts[5])
            values[mass] = (rate, pdf)
    return values


def apply_kfactor(rate: float, mass: int) -> float:
    return rate * KFACTOR_BY_MASS.get(mass, 1.0)


def apply_lo_xsec(rate: float, mass: int) -> float:
    return rate * XSEC_LO_PB_BY_MASS.get(mass, 1.0) * 1000.0


def format_syst_line(name, value, enabled=True):
    prefix = "" if enabled else "#"
    return f"{prefix}{name:<15} lnN      {value}     -"


def build_card(
    mass,
    rate,
    pdf,
    workspace_prefix,
    workspace_dir_prefix,
    bin_name,
    year,
    include_systematics,
    include_l1prefiring,
    simple_background_model=None,
    simple_include_systematics=False,
    multipdf_models=None,
    old_230614_style: bool = False,
):
    workspace = f"{workspace_dir_prefix}{workspace_prefix}{mass}.root"
    if old_230614_style:
        syst_lines = [
            format_syst_line(f"lumi_{year}", "1.023" if year == "2017" else "1.025", True),
            format_syst_line(f"pdf_{year}", f"{pdf}", False),
            format_syst_line(f"pu_{year}", "1.01", False),
            format_syst_line(f"phoid_{year}", "1.043" if year == "2017" else "1.031", False),
            format_syst_line(f"trigsf_{year}", "1.008" if year == "2017" else "1.015", False),
            format_syst_line(f"lepsf_{year}", "1.047" if year == "2017" else "1.031", False),
            format_syst_line(f"eg_scale_{year}", "1.01", False),
        ]
    else:
        syst_lines = [
            format_syst_line(f"lumi_{year}", "1.023" if year == "2017" else "1.025"),
            format_syst_line(f"pdf_{year}", f"{pdf}", include_systematics),
            format_syst_line(f"pu_{year}", "1.01", include_systematics),
            format_syst_line(f"phoid_{year}", "1.043" if year == "2017" else "1.031", include_systematics),
            format_syst_line(f"trigsf_{year}", "1.008" if year == "2017" else "1.015", include_systematics),
            format_syst_line(f"lepsf_{year}", "1.047" if year == "2017" else "1.031", include_systematics),
        ]
        if include_l1prefiring:
            syst_lines.append(format_syst_line(f"L1prefiring_{year}", "1.011", include_systematics))
        syst_lines.append(format_syst_line(f"eg_scale_{year}", "1.01", include_systematics))

    syst_block = "\n".join(syst_lines)
    if simple_background_model is None:
        background_shape = "workspace:roomultipdf"
        if multipdf_models is None:
            multipdf_models = ["dijet", "vv", "atlas"]
        tail_lines = []
        if "dijet" in multipdf_models:
            tail_lines.extend(["dijet_0 flatParam", "dijet_1 flatParam"])
        if "dijet3" in multipdf_models:
            tail_lines.extend(["dijet3_0 flatParam", "dijet3_1 flatParam", "dijet3_2 flatParam"])
        if "vv" in multipdf_models:
            tail_lines.extend(["vv_0    flatParam", "vv_1    flatParam", "vv_2    flatParam"])
        if "atlas" in multipdf_models:
            tail_lines.extend(["atlas_0 flatParam", "atlas_1 flatParam", "atlas_2 flatParam"])
        tail_lines.append("pdf_index   discrete")
        tail_block = "\n".join(tail_lines)
    else:
        background_shape = "workspace:background"
        if not simple_include_systematics:
            syst_block = ""
        tail_map = {
            "dijet": ["dijet_0 flatParam", "dijet_1 flatParam"],
            "dijet3": ["dijet3_0 flatParam", "dijet3_1 flatParam", "dijet3_2 flatParam"],
            "vv": ["vv_0 flatParam", "vv_1 flatParam", "vv_2 flatParam"],
            "atlas": ["atlas_0 flatParam", "atlas_1 flatParam", "atlas_2 flatParam"],
        }
        tail_block = "\n".join(tail_map[simple_background_model])

    return f"""imax 1
jmax 1
kmax *
---------------
shapes signal       {bin_name}  {workspace} workspace:signal
shapes background   {bin_name}  {workspace} {background_shape}
shapes data_obs     {bin_name}  {workspace} workspace:data
---------------
bin {bin_name}
observation -1
------------------------------
bin             {bin_name}          {bin_name}
process         signal     background
process         0          1
rate            {rate}	   1
--------------------------------
{syst_block}
{tail_block}
"""


def build_exegen_script(tag, masses, cards_subdir, num_toys: int, simple_background_model=None, debug_truth_model=None, debug_multipdf_models=None, truth_only_model=None, truth_only_multipdf_models=None, toy_seed: int = 123456, toy_seed_mode: str = "fixed"):
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        f'CARDS_DIR="${{SCRIPT_DIR}}/{cards_subdir}"',
        'TOYS_DIR="${SCRIPT_DIR}/toys"',
        'mkdir -p "${TOYS_DIR}"',
        'cd "${TOYS_DIR}"',
        "",
    ]

    if simple_background_model is not None:
        model_map = [(simple_background_model, None)]
    elif debug_truth_model is not None:
        if debug_multipdf_models is None:
            debug_multipdf_models = ["dijet", "vv", "atlas"]
        index_map = {model: idx for idx, model in enumerate(debug_multipdf_models)}
        model_map = [(debug_truth_model, index_map[debug_truth_model])]
    elif truth_only_model is not None:
        truth_only_multipdf_models = normalize_model_list(truth_only_multipdf_models)
        index_map = {model: idx for idx, model in enumerate(truth_only_multipdf_models)}
        model_map = [(truth_only_model, index_map[truth_only_model])]
    else:
        model_map = [("dijet", 0), ("vv", 1), ("atlas", 2)]
    expecteds = [2, 1, 0]

    for mass in masses:
        card = f"../{cards_subdir}/bias-shapes-Mllg-{mass}.txt"
        lines.append(f'if [[ ! -f "{card}" ]]; then')
        lines.append(f'  echo "Skip mass {mass}: missing {card}"')
        lines.append("else")
        for model, idx in model_map:
            for exp in expecteds:
                job_seed = derive_toy_seed(toy_seed, tag, model, mass, exp, toy_seed_mode)
                name = f"{tag}_{model}_{exp}s{mass}"
                if simple_background_model is None:
                    cmd = (
                        f'combine {card} -M GenerateOnly '
                        f'--setParameters pdf_index={idx} '
                        f'--freezeParameters pdf_index '
                        f'--toysFrequentist -t {num_toys} '
                        f'--expectSignal {exp} '
                        f'--saveToys '
                        f'-s {job_seed} -n {name}'
                    )
                else:
                    cmd = (
                        f'combine {card} -M GenerateOnly '
                        f'--toysNoSystematics '
                        f'-t {num_toys} '
                        f'--expectSignal {exp} '
                        f'--saveToys '
                        f'-s {job_seed} -n {name}'
                    )
                out_primary = f'higgsCombine{name}.GenerateOnly.mH120.{job_seed}.root'
                out_alt = f'higgsCombine{name}.GenerateOnly.mH120.root'
                lines.append(f'  if [[ -s "{out_primary}" || -s "{out_alt}" ]]; then')
                lines.append(f'    echo "Skipping existing toys: {name}"')
                lines.append("  else")
                lines.append(f'    echo "Running: {cmd}"')
                lines.append(f"    {cmd}")
                lines.append("  fi")
        lines.append("fi")
        lines.append("")

    return "\n".join(lines)


def build_condor_job_script(cards_subdir, num_toys: int, simple_background_model=None, truth_only_model=None, truth_only_multipdf_models=None, toy_seed: int = 123456):
    if simple_background_model is not None:
        return f"""#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 6 ]]; then
  echo "Usage: $0 <mass> <model> <pdf_index> <expect_signal> <tag> <seed>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
PDF_INDEX="$3"
EXPECT_SIGNAL="$4"
TAG="$5"
SEED="$6"

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
CMSSW_SRC="$(cd "${{SCRIPT_DIR}}/../.." && pwd)"
TOYS_DIR="${{SCRIPT_DIR}}/toys"
CARD="../{cards_subdir}/bias-shapes-Mllg-${{MASS}}.txt"
NAME="${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${{CMSSW_SRC}}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${{TOYS_DIR}}"
cd "${{TOYS_DIR}}"

if [[ ! -f "${{CARD}}" ]]; then
  echo "Missing datacard: ${{CARD}}" >&2
  exit 1
fi

OUT_PRIMARY="higgsCombine${{NAME}}.GenerateOnly.mH120.${{SEED}}.root"
OUT_ALT="higgsCombine${{NAME}}.GenerateOnly.mH120.root"
if [[ -s "${{OUT_PRIMARY}}" || -s "${{OUT_ALT}}" ]]; then
  echo "Skipping existing toys: ${{NAME}}"
  exit 0
fi

echo "Running: combine ${{CARD}} -M GenerateOnly --toysNoSystematics -t {num_toys} --expectSignal ${{EXPECT_SIGNAL}} --saveToys -s ${{SEED}} -n ${{NAME}}"
combine "${{CARD}}" -M GenerateOnly --toysNoSystematics -t {num_toys} --expectSignal "${{EXPECT_SIGNAL}}" --saveToys -s "${{SEED}}" -n "${{NAME}}"
"""
    return f"""#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 6 ]]; then
  echo "Usage: $0 <mass> <model> <pdf_index> <expect_signal> <tag> <seed>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
PDF_INDEX="$3"
EXPECT_SIGNAL="$4"
TAG="$5"
SEED="$6"

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
CMSSW_SRC="$(cd "${{SCRIPT_DIR}}/../.." && pwd)"
TOYS_DIR="${{SCRIPT_DIR}}/toys"
CARD="../{cards_subdir}/bias-shapes-Mllg-${{MASS}}.txt"
NAME="${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${{CMSSW_SRC}}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${{TOYS_DIR}}"
cd "${{TOYS_DIR}}"

if [[ ! -f "${{CARD}}" ]]; then
  echo "Missing datacard: ${{CARD}}" >&2
  exit 1
fi

OUT_PRIMARY="higgsCombine${{NAME}}.GenerateOnly.mH120.${{SEED}}.root"
OUT_ALT="higgsCombine${{NAME}}.GenerateOnly.mH120.root"
if [[ -s "${{OUT_PRIMARY}}" || -s "${{OUT_ALT}}" ]]; then
  echo "Skipping existing toys: ${{NAME}}"
  exit 0
fi

echo "Running: combine ${{CARD}} -M GenerateOnly --setParameters pdf_index=${{PDF_INDEX}} --freezeParameters pdf_index --toysFrequentist -t {num_toys} --expectSignal ${{EXPECT_SIGNAL}} --saveToys -s ${{SEED}} -n ${{NAME}}"
combine "${{CARD}}" -M GenerateOnly --setParameters "pdf_index=${{PDF_INDEX}}" --freezeParameters pdf_index --toysFrequentist -t {num_toys} --expectSignal "${{EXPECT_SIGNAL}}" --saveToys -s "${{SEED}}" -n "${{NAME}}"
"""


def build_condor_jobs(tag, masses, simple_background_model=None, debug_truth_model=None, debug_multipdf_models=None, truth_only_model=None, truth_only_multipdf_models=None, toy_seed: int = 123456, toy_seed_mode: str = "fixed"):
    if simple_background_model is not None:
        model_map = [(simple_background_model, 0)]
    elif debug_truth_model is not None:
        if debug_multipdf_models is None:
            debug_multipdf_models = ["dijet", "vv", "atlas"]
        index_map = {model: idx for idx, model in enumerate(debug_multipdf_models)}
        model_map = [(debug_truth_model, index_map[debug_truth_model])]
    elif truth_only_model is not None:
        truth_only_multipdf_models = normalize_model_list(truth_only_multipdf_models)
        index_map = {model: idx for idx, model in enumerate(truth_only_multipdf_models)}
        model_map = [(truth_only_model, index_map[truth_only_model])]
    else:
        model_map = [("dijet", 0), ("vv", 1), ("atlas", 2)]
    expecteds = [2, 1, 0]
    lines = []
    for mass in masses:
        for model, idx in model_map:
            for exp in expecteds:
                job_seed = derive_toy_seed(toy_seed, tag, model, mass, exp, toy_seed_mode)
                lines.append(f"{mass} {model} {idx} {exp} {tag} {job_seed}")
    return "\n".join(lines) + "\n"


def build_condor_submit(out_dir: Path):
    setup_name = out_dir.name
    return f"""universe = vanilla
executable = {out_dir}/run_toys_job.sh
batch_name = toy_{setup_name}_m$(MASS)_$(MODEL)_s$(EXPECT_SIGNAL)
arguments = $(MASS) $(MODEL) $(PDF_INDEX) $(EXPECT_SIGNAL) $(TAG) $(SEED)
output = {out_dir}/condor_logs/toys_$(MASS)_$(MODEL)_$(EXPECT_SIGNAL).out
error = {out_dir}/condor_logs/toys_$(MASS)_$(MODEL)_$(EXPECT_SIGNAL).err
log = {out_dir}/condor_logs/toys_$(MASS)_$(MODEL)_$(EXPECT_SIGNAL).log
request_cpus = 1
request_memory = 1000
getenv = True
should_transfer_files = NO
queue MASS MODEL PDF_INDEX EXPECT_SIGNAL TAG SEED from {out_dir}/toy_jobs.txt
"""


def build_fitdiag_script(
    tag,
    masses,
    cards_subdir,
    num_toys: int,
    simple_background_model=None,
    debug_truth_model=None,
    debug_rmin_zero: bool = False,
    debug_multipdf_models=None,
    debug_no_envelope: bool = False,
    truth_only_model=None,
    truth_only_multipdf_models=None,
    zero_rmin_for_zero_inj: bool = False,
    toy_seed: int = 123456,
    toy_seed_mode: str = "fixed",
):
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        f'CARDS_DIR="${{SCRIPT_DIR}}/{cards_subdir}"',
        'TOYS_DIR="${SCRIPT_DIR}/toys"',
        'FITDIAG_DIR="${SCRIPT_DIR}/fitdiag"',
        'mkdir -p "${FITDIAG_DIR}"',
        'cd "${FITDIAG_DIR}"',
        "",
    ]

    if simple_background_model is not None:
        model_map = [(simple_background_model, [])]
    elif debug_truth_model is not None:
        if debug_multipdf_models is None:
            debug_multipdf_models = ["dijet", "vv", "atlas"]
        model_map = [(debug_truth_model, list(range(len(debug_multipdf_models))))]
    elif truth_only_model is not None:
        truth_only_multipdf_models = normalize_model_list(truth_only_multipdf_models)
        fit_indices = [idx for idx, model in enumerate(truth_only_multipdf_models) if model != truth_only_model]
        model_map = [(truth_only_model, fit_indices)]
    else:
        model_map = [("dijet", [1, 2]), ("vv", [0, 2]), ("atlas", [0, 1])]
    fit_model_order = debug_multipdf_models
    if fit_model_order is None and truth_only_model is not None:
        fit_model_order = truth_only_multipdf_models
    fit_labels = {idx: MODEL_LABELS[model] for idx, model in enumerate(fit_model_order or ["dijet", "vv", "atlas"])}
    expecteds = [2, 1, 0]

    for mass in masses:
        card = f"../{cards_subdir}/bias-shapes-Mllg-{mass}.txt"
        lines.append(f'if [[ ! -f "{card}" ]]; then')
        lines.append(f'  echo "Skip mass {mass}: missing {card}"')
        lines.append("else")
        for model, fit_indices in model_map:
            for exp in expecteds:
                job_seed = derive_toy_seed(toy_seed, tag, model, mass, exp, toy_seed_mode)
                toys_file = f"../toys/higgsCombine{tag}_{model}_{exp}s{mass}.GenerateOnly.mH120.{job_seed}.root"
                alt_toys = f"../toys/higgsCombine{tag}_{model}_{exp}s{mass}.GenerateOnly.mH120.root"
                lines.append(f'  if [[ -f "{toys_file}" ]]; then')
                lines.append(f'    TOYS_FILE="{toys_file}"')
                lines.append(f'  elif [[ -f "{alt_toys}" ]]; then')
                lines.append(f'    TOYS_FILE="{alt_toys}"')
                lines.append("  else")
                lines.append(f'    echo "Skip toys for {tag}_{model}_{exp}s{mass}: missing GenerateOnly output"')
                lines.append("    continue")
                lines.append("  fi")
                if simple_background_model is not None or debug_rmin_zero:
                    rmin = "0"
                elif mass == 250:
                    rmin = "-2"
                elif zero_rmin_for_zero_inj and exp == 0:
                    rmin = "0"
                else:
                    rmin = "-5"
                rmax = fitdiag_rmax_for_mass(mass)
                base = f"{tag}{model}{exp}sM{mass}"
                if simple_background_model is not None:
                    label = MODEL_LABELS[simple_background_model]
                    out_file = f"fitDiagnostics{base}{label}.root"
                    cmd = (
                        f'combine {card} -M FitDiagnostics '
                        f'--setParameters r=0 '
                        f'--toysFile "${{TOYS_FILE}}" '
                        f'-t {num_toys} --rMin {rmin} --rMax {rmax} '
                        f'{FITDIAG_COMMON_ARGS} '
                        f'-n {base}{label}'
                    )
                    lines.append(f'  if [[ -s "{out_file}" ]]; then')
                    lines.append(f'    echo "Skipping existing fitDiagnostics: {out_file}"')
                    lines.append("  else")
                    lines.append(f'    echo "Running: {cmd}"')
                    lines.append(f"    {cmd}")
                    lines.append("  fi")
                else:
                    if not debug_no_envelope:
                        env_out = f"fitDiagnostics{base}Envelope.root"
                        env_cmd = (
                            f'combine {card} -M FitDiagnostics '
                            f'--setParameters r=0,pdf_index=0 '
                            f'--toysFile "${{TOYS_FILE}}" '
                            f'-t {num_toys} --rMin {rmin} --rMax {rmax} '
                            f'{FITDIAG_ENVELOPE_ARGS} '
                            f'-n {base}Envelope'
                        )
                        lines.append(f'  if [[ -s "{env_out}" ]]; then')
                        lines.append(f'    echo "Skipping existing fitDiagnostics: {env_out}"')
                        lines.append("  else")
                        lines.append(f'    echo "Running: {env_cmd}"')
                        lines.append(f"    {env_cmd}")
                        lines.append("  fi")
                    for idx in fit_indices:
                        label = fit_labels[idx]
                        out_file = f"fitDiagnostics{base}{label}.root"
                        cmd = (
                            f'combine {card} -M FitDiagnostics '
                            f'--setParameters r=0,pdf_index={idx} '
                            f'--toysFile "${{TOYS_FILE}}" '
                            f'-t {num_toys} --rMin {rmin} --rMax {rmax} '
                            f'--freezeParameters pdf_index '
                            f'{FITDIAG_COMMON_ARGS} '
                            f'-n {base}{label}'
                        )
                        lines.append(f'  if [[ -s "{out_file}" ]]; then')
                        lines.append(f'    echo "Skipping existing fitDiagnostics: {out_file}"')
                        lines.append("  else")
                        lines.append(f'    echo "Running: {cmd}"')
                        lines.append(f"    {cmd}")
                        lines.append("  fi")
        lines.append("fi")
        lines.append("")

    return "\n".join(lines)


def build_fitdiag_condor_job_script(cards_subdir, num_toys: int, simple_background_model=None, debug_rmin_zero: bool = False, zero_rmin_for_zero_inj: bool = False, m2000_dijet_strategy: int = 0, toy_seed: int = 123456):
    if m2000_dijet_strategy not in {0, 1}:
        raise ValueError("m2000_dijet_strategy must be 0 or 1")
    if simple_background_model is not None:
        return f"""#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 7 ]]; then
  echo "Usage: $0 <mass> <model> <expect_signal> <tag> <set_param> <label> <seed>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
EXPECT_SIGNAL="$3"
TAG="$4"
SET_PARAM="$5"
LABEL="$6"
SEED="$7"
if [[ "${{SET_PARAM}}" == "-" ]]; then
  SET_PARAM=""
fi

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
CMSSW_SRC="$(cd "${{SCRIPT_DIR}}/../.." && pwd)"
FITDIAG_DIR="${{SCRIPT_DIR}}/fitdiag"
CARD="../{cards_subdir}/bias-shapes-Mllg-${{MASS}}.txt"
STAGE_PARAM_MACRO="${{SCRIPT_DIR}}/../dump_fitdiag_stage_params.C"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${{CMSSW_SRC}}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${{FITDIAG_DIR}}"
cd "${{FITDIAG_DIR}}"

TOYS_FILE="../toys/higgsCombine${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}.GenerateOnly.mH120.${{SEED}}.root"
ALT_TOYS="../toys/higgsCombine${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}.GenerateOnly.mH120.root"
if [[ -f "${{TOYS_FILE}}" ]]; then
  :
elif [[ -f "${{ALT_TOYS}}" ]]; then
  TOYS_FILE="${{ALT_TOYS}}"
else
  echo "Missing toys for ${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}" >&2
  exit 1
fi

RMIN=0
RMAX=3
if [[ "${{MASS}}" -eq 250 ]]; then
  RMAX=15
elif [[ "${{MASS}}" -gt 250 && "${{MASS}}" -le 750 ]]; then
  RMAX=5
elif [[ "${{MASS}}" -gt 750 ]]; then
  RMAX=10
fi
BASE="${{TAG}}${{MODEL}}${{EXPECT_SIGNAL}}sM${{MASS}}"
FITDIAG_OUT="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.root"
FITDIAG_LOG="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.log"
HIGGSCOMBINE_OUT="${{FITDIAG_DIR}}/higgsCombine${{BASE}}${{LABEL}}.FitDiagnostics.mH120.123456.root"
rm -f "${{FITDIAG_OUT}}" "${{FITDIAG_LOG}}" "${{HIGGSCOMBINE_OUT}}"
run_fitdiag_once() {{
  local r_seed="$1"
  local log_path="$2"
  local extra_args="${{3:-}}"
  echo "Running: combine ${{CARD}} -M FitDiagnostics --setParameters r=${{r_seed}} --toysFile ${{TOYS_FILE}} -t {num_toys} --rMin ${{RMIN}} --rMax ${{RMAX}} {FITDIAG_COMMON_ARGS} ${{extra_args}} -n ${{BASE}}${{LABEL}}"
  set +e
  combine "${{CARD}}" -M FitDiagnostics --setParameters "r=${{r_seed}}" --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin "${{RMIN}}" --rMax "${{RMAX}}" {FITDIAG_COMMON_ARGS} ${{extra_args}} -n "${{BASE}}${{LABEL}}" > "${{log_path}}" 2>&1
  local status=$?
  set -e
  if [[ $status -ne 0 ]]; then
    echo "Warning: FitDiagnostics exited with status $status for ${{BASE}}${{LABEL}}" >&2
  fi
}}

run_fitdiag_once 0 "${{FITDIAG_LOG}}"
if [[ "${{MASS}}" == "250" ]]; then
  BEST_R="$(awk '/Best fit r:/ {{print $4; exit}}' "${{FITDIAG_LOG}}" || true)"
  NEED_RETRY=0
  if [[ -n "${{BEST_R}}" ]] && awk -v r="${{BEST_R}}" 'BEGIN {{exit !((r > 2.7) && (r < 3.3))}}'; then
    NEED_RETRY=1
  fi
  if grep -qE 'Best fit r: .*\\+/- 0\\.000|Unable to determine uncertainties|Minos error calculation failed' "${{FITDIAG_LOG}}"; then
    NEED_RETRY=1
  fi
  if [[ "${{NEED_RETRY}}" == "1" ]]; then
    echo "Best fit or uncertainties problematic at mass 250; retrying with r=15 seed and strategy 1"
    rm -f "${{FITDIAG_OUT}}" "${{HIGGSCOMBINE_OUT}}"
    run_fitdiag_once 15 "${{FITDIAG_LOG}}.retry" "--cminDefaultMinimizerStrategy=1"
    mv -f "${{FITDIAG_LOG}}.retry" "${{FITDIAG_LOG}}"
  fi
fi
if [[ ! -s "${{FITDIAG_OUT}}" ]]; then
  echo "Missing FitDiagnostics output: ${{FITDIAG_OUT}}" >&2
  exit 1
fi
if ! root -l -b -q <<EOF >/dev/null 2>&1
TFile f("${{FITDIAG_OUT}}");
if (f.IsZombie()) gSystem->Exit(2);
if (!f.Get("tree_fit_sb")) gSystem->Exit(3);
gSystem->Exit(0);
EOF
then
  echo "Invalid FitDiagnostics output, missing tree_fit_sb: ${{FITDIAG_OUT}}" >&2
  exit 1
fi
exit 0
"""
    return f"""#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 7 ]]; then
  echo "Usage: $0 <mass> <model> <expect_signal> <tag> <set_param> <label> <seed>" >&2
  exit 2
fi

MASS="$1"
MODEL="$2"
EXPECT_SIGNAL="$3"
TAG="$4"
SET_PARAM="$5"
LABEL="$6"
SEED="$7"
if [[ "${{SET_PARAM}}" == "-" ]]; then
  SET_PARAM=""
fi

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"
CMSSW_SRC="$(cd "${{SCRIPT_DIR}}/../.." && pwd)"
FITDIAG_DIR="${{SCRIPT_DIR}}/fitdiag"
CARD="../{cards_subdir}/bias-shapes-Mllg-${{MASS}}.txt"
STAGE_PARAM_MACRO="${{SCRIPT_DIR}}/../dump_fitdiag_stage_params.C"

source /cvmfs/cms.cern.ch/cmsset_default.sh
cd "${{CMSSW_SRC}}"
eval "$(scramv1 runtime -sh)"

mkdir -p "${{FITDIAG_DIR}}"
cd "${{FITDIAG_DIR}}"

TOYS_FILE="../toys/higgsCombine${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}.GenerateOnly.mH120.${{SEED}}.root"
ALT_TOYS="../toys/higgsCombine${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}.GenerateOnly.mH120.root"
if [[ -f "${{TOYS_FILE}}" ]]; then
  :
elif [[ -f "${{ALT_TOYS}}" ]]; then
  TOYS_FILE="${{ALT_TOYS}}"
else
  echo "Missing toys for ${{TAG}}_${{MODEL}}_${{EXPECT_SIGNAL}}s${{MASS}}" >&2
  exit 1
fi

RMIN={"0" if debug_rmin_zero else '"-5"'}
if [[ "{'1' if (zero_rmin_for_zero_inj or debug_rmin_zero) else '0'}" == "1" && "${{EXPECT_SIGNAL}}" == "0" ]]; then
  RMIN=0
elif [[ "{'0' if debug_rmin_zero else '1'}" == "1" && "${{MASS}}" == "250" ]]; then
  RMIN="-10"
fi
RMAX=3
if [[ "${{MASS}}" -eq 250 ]]; then
  RMAX=15
elif [[ "${{MASS}}" -gt 250 && "${{MASS}}" -le 750 ]]; then
  RMAX=5
elif [[ "${{MASS}}" -gt 750 ]]; then
  RMAX=10
fi

BASE="${{TAG}}${{MODEL}}${{EXPECT_SIGNAL}}sM${{MASS}}"
FITDIAG_OUT="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.root"
FITDIAG_LOG="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.log"
HIGGSCOMBINE_OUT="${{FITDIAG_DIR}}/higgsCombine${{BASE}}${{LABEL}}.FitDiagnostics.mH120.123456.root"
STAGE_NAME="stage1_${{BASE}}${{LABEL}}"
STAGE_OUT="${{FITDIAG_DIR}}/fitDiagnostics${{STAGE_NAME}}.root"
STAGE_LOG="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.stage1.log"
STAGE_PARAM_FILE="${{FITDIAG_DIR}}/fitDiagnostics${{BASE}}${{LABEL}}.stage1.params"
STAGE_HIGGSCOMBINE_OUT="${{FITDIAG_DIR}}/higgsCombine${{STAGE_NAME}}.FitDiagnostics.mH120.123456.root"
rm -f "${{FITDIAG_OUT}}" "${{FITDIAG_LOG}}" "${{HIGGSCOMBINE_OUT}}" "${{STAGE_OUT}}" "${{STAGE_LOG}}" "${{STAGE_PARAM_FILE}}" "${{STAGE_HIGGSCOMBINE_OUT}}"
build_set_parameters() {{
  local r_seed="$1"
  if [[ -n "${{SET_PARAM}}" ]]; then
    printf 'r=%s,%s' "${{r_seed}}" "${{SET_PARAM}}"
  else
    printf 'r=%s' "${{r_seed}}"
  fi
}}
FREEZE_LIST="pdf_index"
case "${{LABEL}}" in
  Dijet)
    FREEZE_LIST="${{FREEZE_LIST}},vv_0,vv_1,vv_2,atlas_0,atlas_1,atlas_2"
    ;;
  VV)
    FREEZE_LIST="${{FREEZE_LIST}},dijet_0,dijet_1,atlas_0,atlas_1,atlas_2"
    ;;
  Atlas)
    FREEZE_LIST="${{FREEZE_LIST}},dijet_0,dijet_1,vv_0,vv_1,vv_2"
    ;;
esac
FREEZE_ARGS="--freezeParameters ${{FREEZE_LIST}}"
FITDIAG_BASE_ARGS="{FITDIAG_COMMON_ARGS}"
FITDIAG_RETRY_ARGS="--cminDefaultMinimizerStrategy=1"
if [[ "${{LABEL}}" == "Envelope" ]]; then
  FREEZE_ARGS=""
  FITDIAG_BASE_ARGS="{FITDIAG_ENVELOPE_ARGS}"
  FITDIAG_RETRY_ARGS="--cminDefaultMinimizerStrategy=1"
fi
run_fitdiag_once() {{
  local r_seed="$1"
  local log_path="$2"
  local strategy_arg="${{3:-}}"
  local extra_args="${{4:-}}"
  local set_override="${{5:-}}"
  local name_override="${{6:-}}"
  local full_set_param
  local combine_name="${{BASE}}${{LABEL}}"
  if [[ -n "${{set_override}}" ]]; then
    full_set_param="${{set_override}}"
  else
    full_set_param="$(build_set_parameters "${{r_seed}}")"
  fi
  if [[ -n "${{name_override}}" ]]; then
    combine_name="${{name_override}}"
  fi
  echo "Running: combine ${{CARD}} -M FitDiagnostics --setParameters ${{full_set_param}} --toysFile ${{TOYS_FILE}} -t {num_toys} --rMin ${{RMIN}} --rMax ${{RMAX}} ${{FREEZE_ARGS}} ${{FITDIAG_BASE_ARGS}} ${{strategy_arg}} ${{extra_args}} -n ${{combine_name}}"
  set +e
  combine "${{CARD}}" -M FitDiagnostics --setParameters "${{full_set_param}}" --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin "${{RMIN}}" --rMax "${{RMAX}}" ${{FREEZE_ARGS}} ${{FITDIAG_BASE_ARGS}} ${{strategy_arg}} ${{extra_args}} -n "${{combine_name}}" > "${{log_path}}" 2>&1
  local status=$?
  set -e
  if [[ $status -ne 0 ]]; then
    echo "Warning: FitDiagnostics exited with status $status for ${{BASE}}${{LABEL}}" >&2
  fi
}}

if [[ "${{MASS}}" == "250" && "${{LABEL}}" != "Envelope" ]]; then
  echo "Running 250 GeV staged FitDiagnostics seed for ${{BASE}}${{LABEL}}"
  run_fitdiag_once 0 "${{STAGE_LOG}}" "--cminDefaultMinimizerStrategy=0" "" "" "${{STAGE_NAME}}"
  STAGED_SET_PARAM=""
  if [[ -s "${{STAGE_OUT}}" ]]; then
    if root -l -b -q "${{STAGE_PARAM_MACRO}}(\\"${{STAGE_OUT}}\\",\\"${{STAGE_PARAM_FILE}}\\",\\"pdf_index\\")" >/dev/null 2>&1 && [[ -s "${{STAGE_PARAM_FILE}}" ]]; then
      STAGED_SET_PARAM="$(tr -d '\\n' < "${{STAGE_PARAM_FILE}}")"
      if [[ -n "${{SET_PARAM}}" && "${{STAGED_SET_PARAM}}" != *"${{SET_PARAM}}"* ]]; then
        STAGED_SET_PARAM="${{STAGED_SET_PARAM}},${{SET_PARAM}}"
      fi
      if [[ -n "${{STAGED_SET_PARAM}}" ]]; then
        echo "Using staged start parameters: ${{STAGED_SET_PARAM}}"
        run_fitdiag_once 0 "${{FITDIAG_LOG}}" "--cminDefaultMinimizerStrategy=0" "" "${{STAGED_SET_PARAM}}"
      else
        echo "Stage parameter dump was empty; falling back to direct fit" >&2
        run_fitdiag_once 0 "${{FITDIAG_LOG}}" "--cminDefaultMinimizerStrategy=0"
      fi
    else
      echo "Failed to dump stage parameters; falling back to direct fit" >&2
      run_fitdiag_once 0 "${{FITDIAG_LOG}}" "--cminDefaultMinimizerStrategy=0"
    fi
  else
    echo "Missing stage-1 output; falling back to direct fit" >&2
    run_fitdiag_once 0 "${{FITDIAG_LOG}}" "--cminDefaultMinimizerStrategy=0"
  fi
  BEST_R="$(awk '/Best fit r:/ {{print $4; exit}}' "${{FITDIAG_LOG}}" || true)"
  NEED_RETRY=0
  if [[ -n "${{BEST_R}}" ]] && awk -v r="${{BEST_R}}" 'BEGIN {{exit !((r > 2.7) && (r < 3.3))}}'; then
    NEED_RETRY=1
  fi
  if grep -qE 'Best fit r: .*\\+/- 0\\.000|Unable to determine uncertainties|Minos error calculation failed' "${{FITDIAG_LOG}}"; then
    NEED_RETRY=1
  fi
  if [[ "${{NEED_RETRY}}" == "1" ]]; then
    echo "Best fit or uncertainties problematic at mass 250; retrying with r=15 seed and strategy 1"
    rm -f "${{FITDIAG_OUT}}" "${{HIGGSCOMBINE_OUT}}"
    run_fitdiag_once 15 "${{FITDIAG_LOG}}.retry" "${{FITDIAG_RETRY_ARGS}}"
    mv -f "${{FITDIAG_LOG}}.retry" "${{FITDIAG_LOG}}"
  fi
else
  FIT_STRATEGY_ARGS="--cminDefaultMinimizerStrategy=0"
  if [[ "${{MASS}}" == "2000" && "${{LABEL}}" == "Dijet" ]]; then
    echo "Using strategy {m2000_dijet_strategy} for the M2000 Dijet fixed fit"
    FIT_STRATEGY_ARGS="--cminDefaultMinimizerStrategy={m2000_dijet_strategy}"
  fi
  run_fitdiag_once 0 "${{FITDIAG_LOG}}" "${{FIT_STRATEGY_ARGS}}"
fi
if [[ ! -s "${{FITDIAG_OUT}}" ]]; then
  echo "Missing FitDiagnostics output: ${{FITDIAG_OUT}}" >&2
  exit 1
fi
if ! root -l -b -q <<EOF >/dev/null 2>&1
TFile f("${{FITDIAG_OUT}}");
if (f.IsZombie()) gSystem->Exit(2);
if (!f.Get("tree_fit_sb")) gSystem->Exit(3);
gSystem->Exit(0);
EOF
then
  echo "Invalid FitDiagnostics output, missing tree_fit_sb: ${{FITDIAG_OUT}}" >&2
  exit 1
fi
exit 0
"""


def build_fitdiag_jobs(
    tag,
    masses,
    simple_background_model=None,
    debug_truth_model=None,
    debug_multipdf_models=None,
    debug_no_envelope: bool = False,
    truth_only_model=None,
    truth_only_multipdf_models=None,
    toy_seed: int = 123456,
    toy_seed_mode: str = "fixed",
):
    if simple_background_model is not None:
        label = MODEL_LABELS[simple_background_model]
        expecteds = [2, 1, 0]
        lines = []
        for mass in masses:
            for exp in expecteds:
                job_seed = derive_toy_seed(toy_seed, tag, simple_background_model, mass, exp, toy_seed_mode)
                lines.append(f"{mass} {simple_background_model} {exp} {tag} r=0 {label} {job_seed}")
        return "\n".join(lines) + "\n"
    if debug_truth_model is not None:
        if debug_multipdf_models is None:
            debug_multipdf_models = ["dijet", "vv", "atlas"]
        fit_specs = []
        if not debug_no_envelope:
            fit_specs.append(("Envelope", "-"))
        fit_specs.extend((MODEL_LABELS[model], f"pdf_index={idx}") for idx, model in enumerate(debug_multipdf_models))
        model_fit_map = {"dijet": fit_specs, "vv": fit_specs, "atlas": fit_specs}
        models = [debug_truth_model]
    elif truth_only_model is not None:
        truth_only_multipdf_models = normalize_model_list(truth_only_multipdf_models)
        fit_specs = []
        if len(truth_only_multipdf_models) > 1:
            fit_specs.append(("Envelope", "-"))
        fit_specs.extend(
            (MODEL_LABELS[model], f"pdf_index={idx}")
            for idx, model in enumerate(truth_only_multipdf_models)
            if model != truth_only_model
        )
        model_fit_map = {truth_only_model: fit_specs}
        models = [truth_only_model]
    else:
        model_fit_map = {
            "dijet": [("Envelope", "-"), ("VV", "pdf_index=1"), ("Atlas", "pdf_index=2")],
            "vv": [("Envelope", "-"), ("Dijet", "pdf_index=0"), ("Atlas", "pdf_index=2")],
            "atlas": [("Envelope", "-"), ("Dijet", "pdf_index=0"), ("VV", "pdf_index=1")],
        }
        models = list(model_fit_map.keys())
    expecteds = [2, 1, 0]
    lines = []
    for mass in masses:
        for model in models:
            fit_specs = model_fit_map[model]
            for exp in expecteds:
                job_seed = derive_toy_seed(toy_seed, tag, model, mass, exp, toy_seed_mode)
                for label, set_param in fit_specs:
                    lines.append(f"{mass} {model} {exp} {tag} {set_param} {label} {job_seed}")
    return "\n".join(lines) + "\n"


def build_fitdiag_condor_submit(out_dir: Path):
    setup_name = out_dir.name
    return f"""universe = vanilla
executable = {out_dir}/run_fitdiag_job.sh
batch_name = fit_{setup_name}_m$(MASS)_$(MODEL)_s$(EXPECT_SIGNAL)_$(LABEL)
arguments = $(MASS) $(MODEL) $(EXPECT_SIGNAL) $(TAG) $(SET_PARAM) $(LABEL) $(SEED)
output = /dev/null
error = {out_dir}/condor_logs/fitdiag_$(MASS)_$(MODEL)_$(EXPECT_SIGNAL)_$(TAG)_$(LABEL).err
log = {out_dir}/condor_logs/fitdiag_$(MASS)_$(MODEL)_$(EXPECT_SIGNAL)_$(TAG)_$(LABEL).log
request_cpus = 1
request_memory = 1000
getenv = True
should_transfer_files = NO
queue MASS MODEL EXPECT_SIGNAL TAG SET_PARAM LABEL SEED from {out_dir}/fitdiag_jobs.txt
"""


def build_makelist_script(tag, simple_background_model=None, debug_truth_model=None, truth_only_model=None):
    if simple_background_model is not None:
        model_map = [simple_background_model]
    elif debug_truth_model is not None:
        model_map = [debug_truth_model]
    elif truth_only_model is not None:
        model_map = [truth_only_model]
    else:
        model_map = ["dijet", "vv", "atlas"]
    expecteds = [0, 1, 2]
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        'cd "${SCRIPT_DIR}"',
        "",
    ]
    for model in model_map:
        for exp in expecteds:
            list_name = f"{tag}{model}{exp}s"
            lines.append(
                f'find fitdiag -maxdepth 1 -type f '
                f'-name \'fitDiagnostics{tag}{model}{exp}sM*.root\' '
                f'! -name \'*_debug.root\' '
                f'! -name \'*_s1.root\' '
                f'! -name \'*_s1_nohesse.root\' '
                f'! -name \'*_test.root\' '
                f'! -name \'*_nohesse.root\' | sort > {list_name}'
            )
    lines.append("")
    return "\n".join(lines)


def build_drawrexe_script(tag, simple_background_model=None, debug_truth_model=None, truth_only_model=None):
    if simple_background_model is not None:
        model_map = [simple_background_model]
    elif debug_truth_model is not None:
        model_map = [debug_truth_model]
    elif truth_only_model is not None:
        model_map = [truth_only_model]
    else:
        model_map = ["dijet", "vv", "atlas"]
    expecteds = [0, 1, 2]
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        'cd "${SCRIPT_DIR}"',
        'export BIAS_WORKSPACE_DIR="${SCRIPT_DIR}"',
        "",
    ]
    for model in model_map:
        for exp in expecteds:
            list_name = f"{tag}{model}{exp}s"
            lines.append(
                f'find fitdiag -maxdepth 1 -type f '
                f'-name \'fitDiagnostics{tag}{model}{exp}sM*.root\' '
                f'! -name \'*_debug.root\' '
                f'! -name \'*_s1.root\' '
                f'! -name \'*_s1_nohesse.root\' '
                f'! -name \'*_test.root\' '
                f'! -name \'*_nohesse.root\' | sort > {list_name}'
            )
            lines.append(f'root -b -q -l \'../drawR.C("{list_name}")\'')
    lines.append("")
    return "\n".join(lines)


def build_medianpull_script(tag, simple_background_model=None, debug_truth_model=None, truth_only_model=None):
    if simple_background_model is not None:
        model_map = [simple_background_model]
    elif debug_truth_model is not None:
        model_map = [debug_truth_model]
    elif truth_only_model is not None:
        model_map = [truth_only_model]
    else:
        model_map = ["dijet", "vv", "atlas"]
    expecteds = [0, 1, 2]
    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        'cd "${SCRIPT_DIR}"',
        'export BIAS_WORKSPACE_DIR="${SCRIPT_DIR}"',
        "",
    ]
    for model in model_map:
        for exp in expecteds:
            list_name = f"{tag}{model}{exp}s"
            lines.append(f'root -b -q -l \'../medianpull_forEXONH.C("{list_name}")\'')
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate bias-shapes-Mllg-<mass>.txt datacards.")
    parser.add_argument(
        "--sigseleff",
        default=(
            "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_Combined/MyDataCards2/"
            "MakeInputFiles/sigseleff2017e_pdfsyst.txt"
        ),
        help="sigseleff*_pdfsyst.txt path (columns: mass ... rate pdf)",
    )
    parser.add_argument("--out-dir",
            default="workspaces_17e",
            help="Output directory for datacards")
    parser.add_argument(
        "--workspace-prefix",
        default="workspace17Estar",
        help="Workspace file prefix",
    )
    parser.add_argument(
        "--workspace-dir-prefix",
        default="../",
        help="Path prefix from datacard directory to workspace ROOT files",
    )
    parser.add_argument("--bin-name", default="mmg", help="Datacard bin name")
    parser.add_argument("--year", default="2017", help="Year label used in systematics")
    parser.add_argument("--channel", default="e", help="Channel label used for manual overrides, e.g. e or m")
    parser.add_argument("--min-mass", type=int, default=250, help="Minimum mass")
    parser.add_argument("--max-mass", type=int, default=5000, help="Maximum mass")
    parser.add_argument("--step", type=int, default=250, help="Mass step")
    parser.add_argument(
        "--comment-systematics",
        action="store_true",
        help="Comment out systematics except lumi",
    )
    parser.add_argument(
        "--no-l1prefiring",
        action="store_true",
        help="Omit L1prefiring line",
    )
    args = parser.parse_args()

    sig_path = Path(args.sigseleff)
    out_dir = Path(args.out_dir)
    out_datacard = out_dir / "datacards"
    out_datacard.mkdir(parents=True, exist_ok=True)

    values = parse_sigseleff(sig_path)
    override_key = f"{args.year}{args.channel}"
    values.update(MANUAL_RATE_PDF_OVERRIDES.get(override_key, {}))

    count = 0
    mass_range = build_mass_range(args.min_mass, args.max_mass, args.step)
    available_masses = []
    for mass in mass_range:
        if mass not in values:
            continue
        available_masses.append(mass)
        rate, pdf = values[mass]
        card = build_card(
            mass,
            rate,
            pdf,
            args.workspace_prefix,
            args.workspace_dir_prefix,
            args.bin_name,
            args.year,
            include_systematics=not args.comment_systematics,
            include_l1prefiring=not args.no_l1prefiring,
        )
        out_path = out_dir / f"datacards/bias-shapes-Mllg-{mass}.txt"
        out_path.write_text(card)
        count += 1

    tag = f"{args.year[-2:]}{args.channel}"
    write_helper_scripts(out_dir, tag, available_masses, "datacards")

    print(f"Wrote {count} datacards to {out_dir}")
    print(f"Wrote toy generation script to {exegen_path}")
    print(f"Wrote Condor job wrapper to {condor_job_path}")
    print(f"Wrote Condor submit file to {condor_submit_path}")
    print(f"Wrote FitDiagnostics script to {fitdiag_path}")
    print(f"Wrote FitDiagnostics Condor job wrapper to {fitdiag_job_path}")
    print(f"Wrote FitDiagnostics Condor submit file to {fitdiag_submit_path}")
    print(f"Wrote makelist script to {makelist_path}")
    print(f"Wrote drawR runner to {drawrexe_path}")
    print(f"Wrote median-pull runner to {drawexe_path}")


if __name__ == "__main__":
    main()
