#!/usr/bin/env python3
"""Main one-shot CLI for bias-study setup."""
from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

from utils import datacard_builder as md
from utils import workspace_builder as mw

OLD_FIXEDPARAM_SIGNAL_RATE_OVERRIDES = {
    250: 12.1,
    500: 16.8,
    750: 17.9,
    1000: 18.7,
    1250: 19.0,
    1500: 19.5,
    1750: 21.0,
    2000: 19.6,
    2250: 20.4,
    2500: 20.8,
    2750: 20.3,
    3000: 20.0,
    3250: 20.3,
    3500: 20.8,
    3750: 21.5,
    4000: 21.0,
    4250: 20.0,
    4500: 20.0,
    4750: 20.0,
    5000: 20.0,
    5500: 20.0,
    6000: 20.0,
}

# Old 230614 semantics should now come directly from sigseleff2018e_pdfsyst.txt
# via parse_sigseleff() plus MANUAL_RATE_PDF_OVERRIDES for extra masses.


def default_paths(year_full: str, channel: str):
    year_short = year_full[-2:]
    lep = "Estar" if channel == "e" else "Mustar"
    data_tag = {
        ("2017", "e"): "SR_tuneP_Data_DoubleEG2017_10.root",
        ("2017", "m"): "SR_tuneP_Data_SingleMuon2017_10.root",
        ("2018", "e"): "SR_tuneP_Data_EGamma2018_10.root",
        ("2018", "m"): "SR_tuneP_Data_SingleMuon2018_10.root",
    }.get((year_full, channel), f"SR_tuneP_Data_{year_full}_{channel}_10.root")
    return {
        "year_short": year_short,
        "lep": lep,
        "workspace_prefix": f"workspace{year_short}{lep}",
        "sigfit": f"/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SignalFit/230220mllg{year_short}{lep}fitResult.txt",
        "sigseleff": f"/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/txt/sigseleff{year_full}{channel}_pdfsyst.txt",
        "data": f"/u/user/yulee/llgm/CMSSW_10_6_27/src/dataset/{data_tag}",
        "out_dir_data": f"workspaces_{year_full}{channel}",
    }


def default_background_seed_file(year_full: str, channel: str) -> str:
    return f"/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/seed_tables/{year_full}{channel}_dimensionless_background_seeds.tsv"


def default_out_dir(
    year_full: str,
    channel: str,
    workspace_mode: str,
    fixedmc_truth_model: str,
    fixedmc_baseline: bool,
    fixedmc_debug_simple: bool,
    fixedmc_debug_multipdf: bool,
    fixedmc_debug_models,
    fixedmc_debug_no_envelope: bool,
    fixedmc_use_old_230614_settings: bool,
    safe_background_functions: bool,
) -> str:
    base = f"workspaces_{year_full}{channel}"
    preset_suffix = "_old230614" if fixedmc_use_old_230614_settings else ""
    safe_suffix = "_safe" if safe_background_functions else ""
    if workspace_mode == "fixedmc":
        if fixedmc_baseline:
            suffix = f"_baseline{preset_suffix}{safe_suffix}"
        elif fixedmc_debug_simple:
            suffix = f"_simple{preset_suffix}{safe_suffix}"
        elif fixedmc_debug_multipdf:
            model_suffix = ""
            if fixedmc_debug_models and fixedmc_debug_models != ["dijet", "vv", "atlas"]:
                model_suffix = "_" + "".join(model[0] for model in fixedmc_debug_models)
            noenv_suffix = "_noenv" if fixedmc_debug_no_envelope else ""
            suffix = f"_multipdf{model_suffix}{noenv_suffix}{preset_suffix}{safe_suffix}"
        else:
            suffix = f"{preset_suffix}{safe_suffix}"
        return f"{base}_{workspace_mode}_{fixedmc_truth_model}{suffix}"
    return f"{base}_{workspace_mode}{preset_suffix}{safe_suffix}"


def write_executable(path: Path, content: str):
    path.write_text(content)
    path.chmod(0o755)


def write_workspace_condor_helpers(
    out_dir: Path,
    macro_paths,
):
    out_dir = out_dir.resolve()
    setup_name = out_dir.name
    jobs_path = out_dir / "workspace_jobs.txt"
    jobs_lines = []
    for macro_path in macro_paths:
        match = re.search(r"(\d+)\.C$", macro_path.name)
        if not match:
            raise RuntimeError(f"Failed to extract mass from workspace macro name: {macro_path}")
        mass = int(match.group(1))
        jobs_lines.append(f"{mass} {macro_path.resolve()}")
    jobs_path.write_text("\n".join(jobs_lines) + ("\n" if jobs_lines else ""))

    job_script = out_dir / "run_workspace_job.sh"
    write_executable(
        job_script,
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                "",
                'if [[ $# -ne 2 ]]; then',
                '  echo "Usage: $0 <mass> <macro>" >&2',
                "  exit 2",
                "fi",
                "",
                'MASS="$1"',
                'ROOT_MACRO="$2"',
                'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
                'TOOLS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"',
                'CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"',
                "",
                "source /cvmfs/cms.cern.ch/cmsset_default.sh",
                'cd "${CMSSW_SRC}"',
                'eval "$(scramv1 runtime -sh)"',
                'cd "${SCRIPT_DIR}"',
                "",
                'if [[ ! -f "${ROOT_MACRO}" ]]; then',
                '  echo "Workspace macro not found for mass ${MASS}: ${ROOT_MACRO}" >&2',
                "  exit 1",
                "fi",
                "",
                'MACRO_NAME="$(basename "${ROOT_MACRO}")"',
                'WORKSPACE_OUT=""',
                'if [[ "${MACRO_NAME}" =~ ^makeRooMultiPdfWorkspace_(.+)\\.C$ ]]; then',
                '  WORKSPACE_OUT="${SCRIPT_DIR}/workspace${BASH_REMATCH[1]}.root"',
                "fi",
                'if [[ -n "${WORKSPACE_OUT}" && -s "${WORKSPACE_OUT}" ]]; then',
                '  echo "Skipping workspace for mass ${MASS}: existing ${WORKSPACE_OUT}"',
                "  exit 0",
                "fi",
                "",
                'echo "Running workspace macro: ${ROOT_MACRO}"',
                'root -l -b -q "${ROOT_MACRO}"',
                'if [[ -n "${WORKSPACE_OUT}" && ! -s "${WORKSPACE_OUT}" ]]; then',
                '  echo "Workspace output missing after ROOT macro for mass ${MASS}: ${WORKSPACE_OUT}" >&2',
                "  exit 1",
                "fi",
                "",
            ]
        )
        + "\n",
    )

    sub_path = out_dir / "workspace.sub"
    sub_path.write_text(
        "\n".join(
            [
                "universe = vanilla",
                f"executable = {job_script}",
                f"batch_name = ws_{setup_name}_m$(MASS)",
                "arguments = $(MASS) $(MACRO)",
                f"output = {out_dir}/condor_logs/workspace_$(MASS).out",
                f"error = {out_dir}/condor_logs/workspace_$(MASS).err",
                f"log = {out_dir}/condor_logs/workspace_$(MASS).log",
                "request_cpus = 1",
                "request_memory = 1000",
                "getenv = True",
                "should_transfer_files = NO",
                f"queue MASS, MACRO from {jobs_path}",
                "",
            ]
        )
    )

    return jobs_path, job_script, sub_path


def write_condor_dag_helpers(out_dir: Path, fixedmc_truth_model: str = "atlas"):
    out_dir = out_dir.resolve()
    setup_name = out_dir.name
    submit_workflow = out_dir / "submit_workflow.sh"
    write_executable(
        submit_workflow,
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
                f'BATCH_NAME="bias_{setup_name}"',
                "",
                'FORCE=0',
                'CONDOR_ARGS=()',
                'for arg in "$@"; do',
                '  case "${arg}" in',
                '    --force) FORCE=1 ;;',
                '    *) CONDOR_ARGS+=("${arg}") ;;',
                '  esac',
                'done',
                "",
                'cd "${SCRIPT_DIR}"',
                'if [[ "${FORCE}" -eq 1 ]]; then',
                '  rm -f workspace*.root',
                '  rm -f toys/higgsCombine*.root toys/higgsCombine*.log',
                '  rm -f fitdiag/fitDiagnostics*.root fitdiag/fitDiagnostics*.log',
                '  rm -f plots/*',
                '  rm -f condor_logs/*',
                'fi',
                "",
                'DAG_ARGS=("${CONDOR_ARGS[@]}")',
                'if [[ "${FORCE}" -eq 1 ]]; then',
                '  DAG_ARGS+=("-force")',
                'fi',
                'condor_submit_dag -batch-name "${BATCH_NAME}" "${DAG_ARGS[@]}" workflow.dag',
                "",
            ]
        )
        + "\n",
    )
    postprocess_job = out_dir / "run_postprocess_job.sh"
    write_executable(
        postprocess_job,
        "\n".join(
            [
                "#!/usr/bin/env bash",
                "set -euo pipefail",
                'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
                'CMSSW_SRC="$(cd "${SCRIPT_DIR}/../.." && pwd)"',
                'TOOLS_DIR="${CMSSW_SRC}/tools"',
                "",
                "source /cvmfs/cms.cern.ch/cmsset_default.sh",
                'cd "${CMSSW_SRC}"',
                'eval "$(scramv1 runtime -sh)"',
                'cd "${SCRIPT_DIR}"',
                "",
                'if [[ -f datacards/bias-shapes-Mllg-250.txt ]]; then',
                '  echo "[postprocess] Running 250 GeV top-bias compare plots"',
                '  for INJECTION in 0 1 2; do',
                '    for MODEL in Dijet VV Atlas; do',
                '      bash "${TOOLS_DIR}/run_plot_fit_compare.sh" "${SCRIPT_DIR}" "${MODEL}" 250 "${INJECTION}" "${INJECTION}" 3 -1e9 || true',
                '    done',
                '  done',
                'fi',
                "",
                'bash make_pull_hists.sh',
                'bash plot_median_pull.sh',
                "",
            ]
        )
        + "\n",
    )

    postprocess_sub = out_dir / "postprocess.sub"
    postprocess_sub.write_text(
        "\n".join(
            [
                "universe = vanilla",
                f"executable = {postprocess_job}",
                f"batch_name = post_{setup_name}",
                f"output = {out_dir}/condor_logs/postprocess.out",
                f"error = {out_dir}/condor_logs/postprocess.err",
                f"log = {out_dir}/condor_logs/postprocess.log",
                "request_cpus = 1",
                "request_memory = 2000",
                "getenv = True",
                "should_transfer_files = NO",
                "queue",
                "",
            ]
        )
    )

    dag_path = out_dir / "workflow.dag"
    dag_path.write_text(
        "\n".join(
            [
                "JOB WS workspace.sub",
                "JOB TOY toy.sub",
                "JOB FIT fitdiag.sub",
                "JOB POST postprocess.sub",
                "",
                "PARENT WS CHILD TOY",
                "PARENT TOY CHILD FIT",
                "PARENT FIT CHILD POST",
                "",
            ]
        )
    )

    return dag_path, postprocess_job, postprocess_sub, submit_workflow


def parse_rate_overrides(text: str):
    overrides = {}
    if not text:
        return overrides
    for chunk in text.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" not in chunk:
            raise ValueError(f"Invalid rate override '{chunk}', expected MASS:RATE")
        mass_text, rate_text = chunk.split(":", 1)
        overrides[int(float(mass_text.strip()))] = float(rate_text.strip())
    return overrides


def default_truth_aware_models(truth_model: str):
    if truth_model in {"vv", "atlas"}:
        return ["vv", "atlas"]
    if truth_model == "dijet3":
        return ["dijet3", "vv", "atlas"]
    return ["dijet", "vv", "atlas"]


def build_mass_test_script(
    year_short: str,
    lep: str,
    tag: str,
    workspace_mode: str,
    fixedmc_truth_model: str,
    fixedmc_baseline: bool,
    fixedmc_debug_simple: bool,
    fixedmc_debug_multipdf: bool,
    fixedmc_debug_models,
    fixedmc_debug_no_envelope: bool,
    num_toys: int,
    fixedmc_use_old_230614_settings: bool,
    m2000_dijet_strategy: int = 0,
    toy_seed: int = 123456,
) -> str:
    label_map = {"dijet": "Dijet", "dijet3": "Dijet3", "vv": "VV", "atlas": "Atlas"}
    compare_macro = '${SCRIPT_DIR}/../compare_fitdiag_shapes.C'
    fitdiag_opts = (
        "--cminPreFit 1 "
        "--robustFit 0 "
        "--cminFallbackAlgo Minuit2,Simplex,0:0.1 "
        "--X-rtd MINIMIZER_freezeDisassociatedParams"
    )
    model_shape_params = {
        "dijet": ["dijet_0", "dijet_1"],
        "dijet3": ["dijet3_0", "dijet3_1", "dijet3_2"],
        "vv": ["vv_0", "vv_1", "vv_2"],
        "atlas": ["atlas_0", "atlas_1", "atlas_2"],
    }

    def freeze_args_for_model(model: str, active_model_names=None) -> str:
        active_model_names = active_model_names or fixedmc_debug_models or ["dijet", "vv", "atlas"]
        inactive = []
        for other in active_model_names:
            if other != model:
                inactive.extend(model_shape_params.get(other, []))
        params = ["pdf_index"] + inactive
        return "--freezeParameters " + ",".join(params)

    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        'cd "${SCRIPT_DIR}"',
        'MASS="${1:-4000}"',
        'EXPECT_SIGNAL="${2:-0}"',
        'fit_strategy() {',
        '  if [[ "${MASS}" == "2000" && "$1" == "Dijet" ]]; then',
        f'    printf "{m2000_dijet_strategy}"',
        '  else',
        '    printf "0"',
        '  fi',
        '}',
        "",
        f'ROOT_MACRO="scripts/makeRooMultiPdfWorkspace_{year_short}{lep}${{MASS}}.C"',
        'CARD="datacards/bias-shapes-Mllg-${MASS}.txt"',
        'if [[ ! -f "${ROOT_MACRO}" ]]; then',
        '  echo "Missing workspace macro: ${ROOT_MACRO}" >&2',
        "  exit 1",
        "fi",
        'if [[ ! -f "${CARD}" ]]; then',
        '  echo "Missing datacard: ${CARD}" >&2',
        "  exit 1",
        "fi",
        "",
        'echo "[1/3] Building workspace for mass ${MASS}"',
        'root -l -b -q "${ROOT_MACRO}"',
        "",
        'mkdir -p toys fitdiag',
        'cd toys',
    ]

    if fixedmc_debug_simple:
        truth_label = fixedmc_truth_model
        toy_name = f"{tag}_{truth_label}_${{EXPECT_SIGNAL}}s${{MASS}}"
        lines.extend([
            'echo "[2/3] Generating toys"',
            f'combine ../${{CARD}} -M GenerateOnly --toysNoSystematics -t {num_toys} --expectSignal "${{EXPECT_SIGNAL}}" --saveToys -s {toy_seed} -n {toy_name}',
            'cd ../fitdiag',
            'TOYS_FILE="../toys/higgsCombine' + toy_name + f'.GenerateOnly.mH120.{toy_seed}.root"',
            'if [[ ! -f "${TOYS_FILE}" ]]; then',
            '  ALT_TOYS="../toys/higgsCombine' + toy_name + '.GenerateOnly.mH120.root"',
            '  TOYS_FILE="${ALT_TOYS}"',
            "fi",
            'echo "[3/3] Running FitDiagnostics"',
            f'RMAX=15; if [[ "${{MASS}}" != "250" ]]; then RMAX=3; fi',
            f'combine ../${{CARD}} -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin 0 --rMax "${{RMAX}}" --freezeParameters pdf_index --cminDefaultMinimizerStrategy="$(fit_strategy {label_map[fixedmc_truth_model]})" {fitdiag_opts} -n {tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_truth_model]} > fit_{fixedmc_truth_model}_debug.log 2>&1',
        ])
        return "\n".join(lines) + "\n"

    if fixedmc_debug_multipdf:
        truth_index = fixedmc_debug_models.index(fixedmc_truth_model)
        truth_label = fixedmc_truth_model
        toy_name = f"{tag}_{truth_label}_${{EXPECT_SIGNAL}}s${{MASS}}"
        lines.extend([
            'echo "[2/3] Generating toys"',
            f'combine ../${{CARD}} -M GenerateOnly --setParameters pdf_index={truth_index} --freezeParameters pdf_index --toysFrequentist -t {num_toys} --expectSignal "${{EXPECT_SIGNAL}}" --saveToys -s {toy_seed} -n {toy_name}',
            'cd ../fitdiag',
            'TOYS_FILE="../toys/higgsCombine' + toy_name + f'.GenerateOnly.mH120.{toy_seed}.root"',
            'if [[ ! -f "${TOYS_FILE}" ]]; then',
            '  ALT_TOYS="../toys/higgsCombine' + toy_name + '.GenerateOnly.mH120.root"',
            '  TOYS_FILE="${ALT_TOYS}"',
            "fi",
            'echo "[3/3] Running FitDiagnostics"',
        ])
        if not fixedmc_debug_no_envelope:
            lines.append(
                f'RMAX=15; if [[ "${{MASS}}" != "250" ]]; then RMAX=3; fi; combine ../${{CARD}} -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin 0 --rMax "${{RMAX}}" --freezeParameters pdf_index --cminDefaultMinimizerStrategy="$(fit_strategy Envelope)" {fitdiag_opts} -n {tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}Envelope > fit_envelope_debug.log 2>&1'
            )
        compare_files = []
        compare_labels = []
        for idx, model in enumerate(fixedmc_debug_models):
            label = label_map[model]
            log_name = f"fit_{model}_debug.log"
            out_name = f"{tag}{truth_label}" + '${EXPECT_SIGNAL}sM${MASS}' + label
            freeze_args = freeze_args_for_model(model, fixedmc_debug_models)
            lines.append(
                f'RMAX=15; if [[ "${{MASS}}" != "250" ]]; then RMAX=3; fi; combine ../${{CARD}} -M FitDiagnostics --setParameters r=0,pdf_index={idx} --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin 0 --rMax "${{RMAX}}" {freeze_args} --cminDefaultMinimizerStrategy="$(fit_strategy {label})" {fitdiag_opts} -n {out_name} 2>&1 | tee {log_name}'
            )
            compare_files.append(f'"fitdiag/fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label}.root"')
            compare_labels.append(f'"{label}"')
        compare_png = f'"compare_{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}.png"'
        if fixedmc_debug_no_envelope and len(compare_files) == 3:
            lines.append(
                "root -l <<EOF\n"
                f'.L {compare_macro}\n'
                f'compare_fitdiag_shapes("fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[0]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[1]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[2]]}.root", {compare_labels[0]}, {compare_labels[1]}, {compare_labels[2]}, {compare_png});\n'
                ".q\n"
                "EOF"
            )
        elif fixedmc_debug_no_envelope:
            lines.append('echo "Skipping compare plot: no-envelope mode with only two fixed models"')
        elif len(compare_files) == 2:
            lines.append(
                "root -l <<EOF\n"
                f'.L {compare_macro}\n'
                f'compare_fitdiag_shapes("fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[0]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[1]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}Envelope.root", {compare_labels[0]}, {compare_labels[1]}, "Envelope", {compare_png});\n'
                ".q\n"
                "EOF"
            )
        else:
            lines.append(
                "root -l <<EOF\n"
                f'.L {compare_macro}\n'
                f'compare_fitdiag_shapes("fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[0]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[1]]}.root", "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label_map[fixedmc_debug_models[2]]}.root", {compare_labels[0]}, {compare_labels[1]}, {compare_labels[2]}, {compare_png}, "fitDiagnostics{tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}Envelope.root", "Envelope");\n'
                ".q\n"
                "EOF"
            )
        return "\n".join(lines) + "\n"

    truth_label = fixedmc_truth_model if workspace_mode == "fixedmc" else "dijet"
    active_models = fixedmc_debug_models if fixedmc_debug_models else (["dijet3", "vv", "atlas"] if truth_label == "dijet3" else ["dijet", "vv", "atlas"])
    truth_index = active_models.index(truth_label) if truth_label in active_models else 0
    toy_name = f"{tag}_{truth_label}_${{EXPECT_SIGNAL}}s${{MASS}}"
    if fixedmc_use_old_230614_settings:
        rmin_expr = '"-5"; if [[ "${EXPECT_SIGNAL}" == "0" ]]; then RMIN="0"; elif [[ "${MASS}" == "250" ]]; then RMIN="-10"; fi'
    else:
        rmin_expr = '"-5"'
    lines.extend([
        'echo "[2/3] Generating toys"',
        f'combine ../${{CARD}} -M GenerateOnly --setParameters pdf_index={truth_index} --freezeParameters pdf_index --toysFrequentist -t {num_toys} --expectSignal "${{EXPECT_SIGNAL}}" --saveToys -s {toy_seed} -n {toy_name}',
        'cd ../fitdiag',
        'TOYS_FILE="../toys/higgsCombine' + toy_name + f'.GenerateOnly.mH120.{toy_seed}.root"',
        'if [[ ! -f "${TOYS_FILE}" ]]; then',
        '  ALT_TOYS="../toys/higgsCombine' + toy_name + '.GenerateOnly.mH120.root"',
        '  TOYS_FILE="${ALT_TOYS}"',
        "fi",
        'echo "[3/3] Running FitDiagnostics"',
        f'RMIN={rmin_expr}',
        'RMAX=3',
        'if [[ "${MASS}" -gt 250 ]]; then RMAX=5; fi',
        'if [[ "${MASS}" -gt 750 ]]; then RMAX=10; fi',
            f'combine ../${{CARD}} -M FitDiagnostics --setParameters r=0,pdf_index=0 --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin "${{RMIN}}" --rMax "${{RMAX}}" --freezeParameters pdf_index --cminDefaultMinimizerStrategy="$(fit_strategy Envelope)" {fitdiag_opts} -n {tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}Envelope 2>&1 | tee fit_envelope_debug.log',
    ])
    alt_models = [model for model in active_models if model != truth_label]
    for model in alt_models:
        idx = active_models.index(model)
        label = label_map[model]
        freeze_args = freeze_args_for_model(model, active_models)
        lines.append(
            f'combine ../${{CARD}} -M FitDiagnostics --setParameters r=0,pdf_index={idx} --toysFile "${{TOYS_FILE}}" -t {num_toys} --rMin "${{RMIN}}" --rMax "${{RMAX}}" {freeze_args} --cminDefaultMinimizerStrategy="$(fit_strategy {label})" {fitdiag_opts} -n {tag}{truth_label}${{EXPECT_SIGNAL}}sM${{MASS}}{label} > fit_{model}_debug.log 2>&1'
        )
    return "\n".join(lines) + "\n"


def generate_workspaces(
    out_dir: Path,
    scripts_dir: Path,
    sigfit: Path,
    year_short: str,
    lep: str,
    data: str,
    min_mass: int,
    max_mass: int,
    step: int,
    workspace_mode: str,
    fixedmc_truth_model: str,
    fixedmc_events: int,
    fixedmc_yields: dict,
    fixedmc_signal_model: str,
    fixedmc_debug_simple: bool,
    fixedmc_debug_bins: int,
    fixedmc_debug_multipdf: bool,
    fixedmc_debug_models,
    fixedmc_use_old_230614_settings: bool,
    safe_background_functions: bool,
    dimensionless_dijet: bool,
    background_basis: str,
    include_extra_high_masses: bool,
    background_seed_file: str | None,
    fixedmc_workspace_prefit: bool,
    orthogonal_dijet_pivot_gev: float,
    rawmapped_atlas2_min: float | None,
):
    masses, params = mw.parse_sigfit(sigfit)
    available_workspace = dict(zip(masses, params))
    background_seed_table = mw.load_background_seed_table(background_seed_file)
    mass_range = mw.build_mass_range(min_mass, max_mass, step, include_extra_high_masses=include_extra_high_masses)
    workspace_masses = []
    macro_paths = []
    for mass in mass_range:
        if mass not in available_workspace:
            continue
        macro = mw.build_macro(
            year_short,
            lep,
            mass,
            available_workspace[mass],
            data,
            workspace_mode=workspace_mode,
            fixedmc_truth_model=fixedmc_truth_model,
            fixedmc_events=fixedmc_yields.get(mass, fixedmc_events),
            fixedmc_signal_model=fixedmc_signal_model,
            fixedmc_debug_simple=fixedmc_debug_simple,
            fixedmc_debug_bins=fixedmc_debug_bins,
            fixedmc_debug_multipdf=fixedmc_debug_multipdf,
            fixedmc_debug_models=fixedmc_debug_models,
            fixedmc_use_old_230614_settings=fixedmc_use_old_230614_settings,
            safe_background_functions=safe_background_functions,
            dimensionless_dijet=dimensionless_dijet,
            background_basis=background_basis,
            background_seed_table=background_seed_table,
            fixedmc_workspace_prefit=fixedmc_workspace_prefit,
            orthogonal_dijet_pivot_gev=orthogonal_dijet_pivot_gev,
            rawmapped_atlas2_min=rawmapped_atlas2_min,
        )
        out_path = scripts_dir / f"makeRooMultiPdfWorkspace_{year_short}{lep}{mass}.C"
        out_path.write_text(macro)
        macro_paths.append(out_path)
        workspace_masses.append(mass)
    runner_path = mw.write_runner(out_dir, macro_paths, "make_workspaces.sh")
    return workspace_masses, macro_paths, runner_path


def generate_datacards(out_dir: Path, datacards_dir: Path, sigseleff: Path, year: str, channel: str, workspace_prefix: str, workspace_dir_prefix: str, bin_name: str, min_mass: int, max_mass: int, step: int, comment_systematics: bool, no_l1prefiring: bool, apply_kfactor: bool, apply_lo_xsec: bool, workspace_mode: str, fixedmc_signal_scale: float, fixedmc_signal_rate_mode: str, fixedmc_signal_fraction: float, fixedmc_signal_constant: float, fixedmc_signal_rate_overrides: dict, fixedmc_yields: dict, fixedmc_events: int, num_toys: int, fixedmc_truth_model: str, fixedmc_debug_simple: bool, fixedmc_debug_multipdf: bool, fixedmc_debug_models, fixedmc_debug_no_envelope: bool, fixedmc_use_old_230614_settings: bool, include_extra_high_masses: bool, m2000_dijet_strategy: int = 0, toy_seed: int = 123456, toy_seed_mode: str = "fixed"):
    sig_values = md.parse_sigseleff(sigseleff)
    sig_values.update(md.MANUAL_RATE_PDF_OVERRIDES.get(f"{year}{channel}", {}))
    card_masses = []
    for mass in md.build_mass_range(min_mass, max_mass, step, include_extra_high_masses=include_extra_high_masses):
        if mass not in sig_values:
            continue
        card_masses.append(mass)
        rate, pdf = sig_values[mass]
        if apply_lo_xsec:
            rate = md.apply_lo_xsec(rate, mass)
        if apply_kfactor:
            rate = md.apply_kfactor(rate, mass)
        if workspace_mode == "fixedmc":
            if fixedmc_signal_rate_mode == "scale_nominal":
                rate *= fixedmc_signal_scale
            elif fixedmc_signal_rate_mode == "fraction_of_bkg":
                bkg_yield = fixedmc_yields.get(mass, fixedmc_events)
                rate = bkg_yield * fixedmc_signal_fraction
            elif fixedmc_signal_rate_mode == "constant":
                rate = fixedmc_signal_constant
        if mass in fixedmc_signal_rate_overrides:
            rate = fixedmc_signal_rate_overrides[mass]
        card = md.build_card(
            mass,
            rate,
            pdf,
            workspace_prefix,
            workspace_dir_prefix,
            bin_name,
            year,
            include_systematics=not comment_systematics,
            include_l1prefiring=not no_l1prefiring,
            simple_background_model=fixedmc_truth_model if fixedmc_debug_simple else None,
            simple_include_systematics=(fixedmc_debug_simple and (not comment_systematics)),
            multipdf_models=(
                fixedmc_debug_models
                if (fixedmc_debug_multipdf or (fixedmc_use_old_230614_settings and workspace_mode == "fixedmc"))
                else None
            ),
            old_230614_style=fixedmc_use_old_230614_settings,
        )
        (datacards_dir / f"bias-shapes-Mllg-{mass}.txt").write_text(card)

    tag = f"{year[-2:]}{channel}"
    md.write_helper_scripts(
        out_dir,
        tag,
        card_masses,
        "datacards",
        num_toys=num_toys,
        simple_background_model=fixedmc_truth_model if fixedmc_debug_simple else None,
        debug_truth_model=fixedmc_truth_model if fixedmc_debug_multipdf else None,
        debug_rmin_zero=fixedmc_debug_simple or fixedmc_debug_multipdf,
        debug_multipdf_models=fixedmc_debug_models if fixedmc_debug_multipdf else None,
        debug_no_envelope=fixedmc_debug_no_envelope if fixedmc_debug_multipdf else False,
        truth_only_model=(fixedmc_truth_model if (fixedmc_use_old_230614_settings and not fixedmc_debug_simple and not fixedmc_debug_multipdf) else None),
        truth_only_multipdf_models=(fixedmc_debug_models if (fixedmc_use_old_230614_settings and not fixedmc_debug_simple and not fixedmc_debug_multipdf) else None),
        zero_rmin_for_zero_inj=(fixedmc_use_old_230614_settings and not fixedmc_debug_simple and not fixedmc_debug_multipdf),
        m2000_dijet_strategy=m2000_dijet_strategy,
        toy_seed=toy_seed,
        toy_seed_mode=toy_seed_mode,
    )
    return card_masses


def main():
    parser = argparse.ArgumentParser(description="One-shot bias-study setup: workspaces + datacards + helper scripts.")
    parser.add_argument("--year", default="2017", help="Full year label, e.g. 2017 or 2018")
    parser.add_argument("--channel", default="e", help="Channel label: e or m")
    parser.add_argument("--sigfit", help="Signal-fit parameter file")
    parser.add_argument("--sigseleff", help="Signal efficiency/pdf systematic file")
    parser.add_argument("--data", help="Input SR data ROOT file")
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
        help="Truth model used to generate pseudo-data inside the workspace in fixedmc mode",
    )
    parser.add_argument(
        "--fixedmc-events",
        type=int,
        default=423,
        help="Number of pseudo-events generated inside the workspace in fixedmc mode",
    )
    parser.add_argument(
        "--fixedmc-yields",
        help="Optional text file with per-mass pseudo-data yields: '<mass> <events>'",
    )
    parser.add_argument(
        "--fixedmc-signal-scale",
        type=float,
        default=0.05,
        help="LEGACY: scale factor applied to the signal rate column in fixedmc mode",
    )
    parser.add_argument(
        "--fixedmc-signal-rate-mode",
        choices=["scale_nominal", "fraction_of_bkg", "constant"],
        default="constant",
        help="LEGACY: how to set the signal rate in fixedmc mode; old230614 settings override this to the sigseleff nominal rates",
    )
    parser.add_argument(
        "--fixedmc-signal-fraction",
        type=float,
        default=0.01,
        help="LEGACY: if fixedmc-signal-rate-mode=fraction_of_bkg, use signal rate = fraction * pseudo-data background yield",
    )
    parser.add_argument(
        "--fixedmc-signal-constant",
        type=float,
        default=1.0,
        help="LEGACY: if fixedmc-signal-rate-mode=constant, use this fixed nominal signal rate for all masses",
    )
    parser.add_argument(
        "--fixedmc-signal-rate-overrides",
        default="",
        help="LEGACY: comma-separated MASS:RATE overrides applied after the fixedmc signal-rate mode, e.g. '4000:21,5000:7.5'",
    )
    parser.add_argument(
        "--fixedmc-use-old-fixedparam-rates",
        action="store_true",
        help="LEGACY: apply the old fixedParam mass-dependent signal rates as fixedmc signal-rate overrides",
    )
    parser.add_argument(
        "--fixedmc-use-old-230614-settings",
        action="store_true",
        help="Recommended old-study compatibility mode for 2018e: use sigseleff rates, lumi-only syst block, truth-specific helper scripts, and 0s rMin=0 with 1s/2s rMin=-5",
    )
    parser.add_argument(
        "--fixedmc-use-validated-ortho-settings",
        action="store_true",
        help=(
            "Channel-generic form of the fixedMC production settings validated by the "
            "2018e orthogonal-Dijet study: 659 events, nominal sigseleff rates, "
            "lumi-only systematics, truth-specific jobs, and the validated r ranges"
        ),
    )
    parser.add_argument(
        "--safe-background-functions",
        action="store_true",
        help="Use numerically safe scaled VV/Atlas formulas while keeping the rest of the selected setup semantics (default)",
    )
    parser.add_argument(
        "--unsafe-background-functions",
        action="store_false",
        dest="safe_background_functions",
        help="LEGACY: use the original raw VV/Atlas formulas instead of the default safe scaled versions",
    )
    parser.add_argument(
        "--dimensionless-dijet",
        action="store_true",
        help="Use m/13000 in the Dijet formula for numerical stability (default)",
    )
    parser.add_argument(
        "--raw-dijet",
        action="store_false",
        dest="dimensionless_dijet",
        help="LEGACY: use the old raw Dijet formula instead of the dimensionless version",
    )
    parser.add_argument(
        "--fixedmc-signal-model",
        choices=["analysis", "simplegauss"],
        default="analysis",
        help="Signal pdf used inside fixedmc workspaces; simplegauss is useful for debugging fit pathologies",
    )
    parser.add_argument(
        "--fixedmc-debug-simple",
        action="store_true",
        help="LEGACY: use a minimal fixedmc workspace with one background pdf + one signal pdf, without RooMultiPdf or pdf_index",
    )
    parser.add_argument(
        "--fixedmc-baseline",
        action="store_true",
        help="Convenience baseline mode for fixedmc sanity checks: Dijet-only multipdf debug with rMin=0 and no Envelope",
    )
    parser.add_argument(
        "--fixedmc-debug-multipdf",
        action="store_true",
        help="Use a debug fixedmc workspace with RooMultiPdf enabled, but only generate and fit one selected truth model with rMin=0; recommended for isolating model-dependent bias",
    )
    parser.add_argument(
        "--fixedmc-debug-models",
        default="",
        help="Comma-separated background models kept in the workspace multipdf, e.g. 'dijet,vv,atlas' or 'vv,atlas'; when omitted, default is all three models for old-study compatibility",
    )
    parser.add_argument(
        "--truth-aware-default-models",
        action="store_true",
        help="When --fixedmc-debug-models is omitted, use a reduced default model set by truth (currently vv/atlas truth -> vv,atlas) instead of the old-study all-model default",
    )
    parser.add_argument(
        "--fixedmc-debug-systematics",
        action="store_true",
        help="LEGACY: in fixedmc simple-debug mode, keep the lnN systematics block in the datacard instead of stripping it",
    )
    parser.add_argument(
        "--fixedmc-debug-no-envelope",
        action="store_true",
        help="In fixedmc debug multipdf mode, skip Envelope fits and only run fixed background fits",
    )
    parser.add_argument(
        "--fixedmc-debug-bins",
        type=int,
        default=200,
        help="LEGACY: in fixedmc simple-debug mode, set the observable bin count used in the workspace",
    )
    parser.add_argument(
        "--background-seed-file",
        help="Optional seed table '<mass> <model> <p0> <p1> <p2>' used to override fixedMC background start values; defaults to a per-year/channel table if present",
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
        help="Background parameter basis. centered_safe centers exponent logs at x0=mass/13000; centered_safe_fixed_endpoint also fixes VV/Atlas endpoint powers to 10 at 250 GeV for A/B testing; centered_safe_narrow_endpoint_250 keeps VV/Atlas endpoint powers narrowly floating around seed-table values and tightens the log-curvature term at 250 GeV; dimensionless_rawmapped_250 maps the rawbounded denominator deformation to a dimensionless z=log(m/m0) exponential at 250 GeV; dimensionless_rawmapped_250_500 applies the same mapping at 250 and 500 GeV; dimensionless_rawmapped_fixed_endpoint applies it at every mass with VV/Atlas endpoint powers fixed to 10; dimensionless_rawmapped_fixed_endpoint_orthodijet keeps that model and re-pivots only Dijet at a configurable decorrelation scale (7.5 GeV by default); centered_safe_loworder_250 removes the VV/Atlas log-slope term at 250 GeV; safe_250_regularized keeps safe formulas but uses 250/500-blended VV/Atlas seeds and narrow 250 bounds; rawlegacy2_bounded uses raw legacy formulas with finite bounds.",
    )
    parser.add_argument(
        "--orthogonal-dijet-pivot-gev",
        type=float,
        default=mw.ORTHOGONAL_DIJET_PIVOT_GEV,
        help="Dijet logarithm pivot in GeV for the orthodijet basis; default 7.5 is the validated nominal",
    )
    parser.add_argument(
        "--rawmapped-atlas2-min",
        type=float,
        help="Diagnostic override for the Atlas curvature lower bound in a rawmapped fixed-endpoint basis",
    )
    parser.add_argument(
        "--fixedmc-m2000-dijet-strategy",
        type=int,
        choices=[0, 1],
        default=0,
        help="Minuit strategy for the M2000 fixed Dijet fit; 0 is the validated production default and 1 remains available for A/B diagnostics",
    )
    parser.add_argument(
        "--fixedmc-skip-workspace-prefit",
        dest="fixedmc_workspace_prefit",
        action="store_false",
        help="In fixedMC old-study mode, import seed-table background parameters without the workspace-level fitTo(data) prefit",
    )
    parser.add_argument("--out-dir", help="Workspace/output directory")
    parser.add_argument("--workspace-prefix", help="Workspace file prefix")
    parser.add_argument("--workspace-dir-prefix", default="../", help="Path from datacard dir to workspace ROOT files")
    parser.add_argument("--bin-name", default="mmg", help="Datacard bin name")
    parser.add_argument("--min-mass", type=int, default=250)
    parser.add_argument("--max-mass", type=int, default=5000)
    parser.add_argument("--step", type=int, default=250)
    extra_high_mass_group = parser.add_mutually_exclusive_group()
    extra_high_mass_group.add_argument(
        "--include-extra-high-masses",
        dest="include_extra_high_masses",
        action="store_true",
        help="Append the legacy 5500/6000 mass points in addition to the explicit min/max range",
    )
    extra_high_mass_group.add_argument(
        "--no-extra-high-masses",
        dest="include_extra_high_masses",
        action="store_false",
        help="Only generate the explicit min/max mass range",
    )
    parser.add_argument("--num-toys", type=int, default=100, help="Number of toys for GenerateOnly and FitDiagnostics")
    parser.add_argument("--toy-seed", type=int, default=123456, help="Base random seed for GenerateOnly toy production")
    parser.add_argument(
        "--toy-seed-mode",
        choices=md.TOY_SEED_MODES,
        default="fixed",
        help="Use the base seed for every job or derive a reproducible seed per tag/truth/mass/injection job",
    )
    parser.add_argument("--comment-systematics", action="store_true")
    parser.add_argument("--no-l1prefiring", action="store_true")
    parser.add_argument(
        "--apply-kfactor",
        action="store_true",
        help="Apply the mass-dependent NLO k-factor table to the signal rate column from sigseleff*.txt",
    )
    parser.add_argument(
        "--apply-lo-xsec",
        action="store_true",
        help="Apply the mass-dependent LO cross section table in pb to the signal rate column from sigseleff*.txt",
    )
    parser.set_defaults(safe_background_functions=True, dimensionless_dijet=True)
    parser.set_defaults(include_extra_high_masses=True)
    parser.set_defaults(fixedmc_workspace_prefit=True)
    args = parser.parse_args()
    if args.toy_seed <= 0:
        parser.error("--toy-seed must be a positive integer")
    if not math.isfinite(args.orthogonal_dijet_pivot_gev) or args.orthogonal_dijet_pivot_gev <= 0:
        parser.error("--orthogonal-dijet-pivot-gev must be finite and positive")
    if args.rawmapped_atlas2_min is not None and not math.isfinite(args.rawmapped_atlas2_min):
        parser.error("--rawmapped-atlas2-min must be finite")
    if args.fixedmc_baseline and args.workspace_mode != "fixedmc":
        parser.error("--fixedmc-baseline is only valid with --workspace-mode fixedmc")
    if args.fixedmc_baseline and args.fixedmc_debug_simple:
        parser.error("--fixedmc-baseline and --fixedmc-debug-simple are mutually exclusive")
    if args.fixedmc_debug_simple and args.fixedmc_debug_multipdf:
        parser.error("--fixedmc-debug-simple and --fixedmc-debug-multipdf are mutually exclusive")
    if args.background_basis in {"centered_safe", "centered_safe_fixed_endpoint", "centered_safe_narrow_endpoint_250", "dimensionless_rawmapped_250", "dimensionless_rawmapped_250_500", "dimensionless_rawmapped_fixed_endpoint", "dimensionless_rawmapped_fixed_endpoint_orthodijet", "centered_safe_loworder_250", "safe_250_regularized"} and (
        not args.safe_background_functions or not args.dimensionless_dijet
    ):
        parser.error(f"--background-basis {args.background_basis} requires --safe-background-functions and --dimensionless-dijet")
    if args.background_basis == "rawlegacy2_bounded" and (
        args.safe_background_functions or args.dimensionless_dijet
    ):
        parser.error("--background-basis rawlegacy2_bounded requires --unsafe-background-functions and --raw-dijet")

    if args.fixedmc_baseline:
        args.fixedmc_debug_multipdf = True
        args.fixedmc_debug_no_envelope = True
        args.fixedmc_truth_model = "dijet"
        args.fixedmc_debug_models = "dijet"
    elif not args.fixedmc_debug_models:
        if args.truth_aware_default_models:
            args.fixedmc_debug_models = ",".join(default_truth_aware_models(args.fixedmc_truth_model))
        else:
            args.fixedmc_debug_models = "dijet3,vv,atlas" if args.fixedmc_truth_model == "dijet3" else "dijet,vv,atlas"
    canonical_models = ["dijet", "dijet3", "vv", "atlas"]
    fixedmc_debug_models = []
    for model in [part.strip() for part in args.fixedmc_debug_models.split(",") if part.strip()]:
        if model not in canonical_models:
            parser.error(f"Unsupported --fixedmc-debug-models entry: {model}")
        if model not in fixedmc_debug_models:
            fixedmc_debug_models.append(model)
    if not fixedmc_debug_models:
        parser.error("--fixedmc-debug-models must include at least one model")
    fixedmc_debug_models = [model for model in canonical_models if model in fixedmc_debug_models]
    if args.fixedmc_debug_multipdf and args.fixedmc_truth_model not in fixedmc_debug_models:
        parser.error("--fixedmc-truth-model must be included in --fixedmc-debug-models")
    if args.fixedmc_use_old_230614_settings and args.fixedmc_use_validated_ortho_settings:
        parser.error(
            "--fixedmc-use-old-230614-settings and "
            "--fixedmc-use-validated-ortho-settings are mutually exclusive"
        )
    if args.fixedmc_use_old_230614_settings:
        if args.year != "2018" or args.channel != "e":
            parser.error("--fixedmc-use-old-230614-settings currently supports only --year 2018 --channel e")
    if args.fixedmc_use_validated_ortho_settings:
        if args.workspace_mode != "fixedmc":
            parser.error("--fixedmc-use-validated-ortho-settings requires --workspace-mode fixedmc")
        # Reuse the already validated low-level production semantics.  The
        # legacy-named CLI remains restricted to 2018e; this explicit option
        # is the channel-generic extension used for 2017e/2017m/2018m tests.
        args.fixedmc_use_old_230614_settings = True
    if args.fixedmc_use_old_230614_settings:
        # Old 230614 datacards took the nominal signal rate directly from sigseleff.
        args.fixedmc_signal_rate_mode = "scale_nominal"
        args.fixedmc_signal_scale = 1.0
        args.fixedmc_events = 659
        # Keep the stabilized function basis unless the caller explicitly asks
        # for the legacy raw forms with --unsafe-background-functions/--raw-dijet.
        # The old-230614 mode is used here for rates, yields, and job layout;
        # forcing raw formulas reintroduces the low-mass fit instabilities.

    defaults = default_paths(args.year, args.channel)
    year_short = defaults["year_short"]
    lep = defaults["lep"]
    sigfit = Path(args.sigfit or defaults["sigfit"])
    sigseleff = Path(args.sigseleff or defaults["sigseleff"])
    data = args.data or defaults["data"]
    background_seed_file = args.background_seed_file or default_background_seed_file(args.year, args.channel)
    if not Path(background_seed_file).exists():
        background_seed_file = None
    out_dir = Path(
        args.out_dir
        or default_out_dir(
            args.year,
            args.channel,
            args.workspace_mode,
            args.fixedmc_truth_model,
            args.fixedmc_baseline,
            args.fixedmc_debug_simple,
            args.fixedmc_debug_multipdf,
            fixedmc_debug_models,
        args.fixedmc_debug_no_envelope,
        args.fixedmc_use_old_230614_settings,
        args.safe_background_functions,
    )
    )
    workspace_prefix = args.workspace_prefix or defaults["workspace_prefix"]
    fixedmc_yields = mw.parse_fixedmc_yields(Path(args.fixedmc_yields)) if args.fixedmc_yields else {}
    fixedmc_signal_rate_overrides = parse_rate_overrides(args.fixedmc_signal_rate_overrides)
    if args.fixedmc_use_old_fixedparam_rates:
        fixedmc_signal_rate_overrides = {
            **OLD_FIXEDPARAM_SIGNAL_RATE_OVERRIDES,
            **fixedmc_signal_rate_overrides,
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    scripts_dir = out_dir / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    datacards_dir = out_dir / "datacards"
    datacards_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "condor_logs").mkdir(parents=True, exist_ok=True)

    workspace_masses, macro_paths, runner_path = generate_workspaces(
        out_dir,
        scripts_dir,
        sigfit,
        year_short,
        lep,
        data,
        args.min_mass,
        args.max_mass,
        args.step,
        args.workspace_mode,
        args.fixedmc_truth_model,
        args.fixedmc_events,
        fixedmc_yields,
        args.fixedmc_signal_model,
        args.fixedmc_debug_simple,
        args.fixedmc_debug_bins,
        args.fixedmc_debug_multipdf,
        fixedmc_debug_models,
        args.fixedmc_use_old_230614_settings,
        args.safe_background_functions,
        args.dimensionless_dijet,
        args.background_basis,
        args.include_extra_high_masses,
        background_seed_file,
        args.fixedmc_workspace_prefit,
        args.orthogonal_dijet_pivot_gev,
        args.rawmapped_atlas2_min,
    )
    workspace_jobs_path, workspace_job_script, workspace_sub_path = write_workspace_condor_helpers(
        out_dir,
        macro_paths,
    )
    workflow_dag_path, postprocess_job_script, postprocess_sub_path, submit_workflow_script = write_condor_dag_helpers(out_dir, args.fixedmc_truth_model)

    card_masses = generate_datacards(
        out_dir,
        datacards_dir,
        sigseleff,
        args.year,
        args.channel,
        workspace_prefix,
        args.workspace_dir_prefix,
        args.bin_name,
        args.min_mass,
        args.max_mass,
        args.step,
        args.comment_systematics or ((args.fixedmc_debug_simple or args.fixedmc_debug_multipdf) and not args.fixedmc_debug_systematics),
        args.no_l1prefiring,
        args.apply_kfactor,
        args.apply_lo_xsec,
        args.workspace_mode,
        args.fixedmc_signal_scale,
        args.fixedmc_signal_rate_mode,
        args.fixedmc_signal_fraction,
        args.fixedmc_signal_constant,
        fixedmc_signal_rate_overrides,
        fixedmc_yields,
        args.fixedmc_events,
        args.num_toys,
        args.fixedmc_truth_model,
        args.fixedmc_debug_simple,
        args.fixedmc_debug_multipdf,
        fixedmc_debug_models,
        args.fixedmc_debug_no_envelope,
        args.fixedmc_use_old_230614_settings,
        args.include_extra_high_masses,
        args.fixedmc_m2000_dijet_strategy,
        args.toy_seed,
        args.toy_seed_mode,
    )

    tag = f"{args.year[-2:]}{args.channel}"
    write_executable(
        out_dir / "run_mass4000_test.sh",
        build_mass_test_script(
            year_short,
            lep,
            tag,
            args.workspace_mode,
            args.fixedmc_truth_model,
            args.fixedmc_baseline,
            args.fixedmc_debug_simple,
            args.fixedmc_debug_multipdf,
            fixedmc_debug_models,
            args.fixedmc_debug_no_envelope,
            args.num_toys,
            args.fixedmc_use_old_230614_settings,
            args.fixedmc_m2000_dijet_strategy,
            args.toy_seed,
        ),
    )

    print(f"Prepared bias-study setup in {out_dir}")
    print(f"Workspace macros: {len(workspace_masses)}")
    print(f"Datacards: {len(card_masses)}")
    print(f"Workspace runner: {runner_path}")
    print(f"Workspace condor jobs: {workspace_jobs_path}")
    print(f"Workspace condor submit: {workspace_sub_path}")
    print(f"Workflow DAG: {workflow_dag_path}")
    print(f"Workflow submit helper: {submit_workflow_script}")
    print(f"Postprocess condor wrapper: {postprocess_job_script}")
    print(f"Postprocess condor submit: {postprocess_sub_path}")
    print(f"Toy runner: {out_dir / 'run_toys.sh'}")
    print(f"Toy submit: {out_dir / 'toy.sub'}")
    print(f"FitDiagnostics runner: {out_dir / 'run_fitdiag.sh'}")
    print(f"FitDiagnostics submit: {out_dir / 'fitdiag.sub'}")
    print(f"4000 GeV test runner: {out_dir / 'run_mass4000_test.sh'}")
    print(f"Pull-hist runner: {out_dir / 'make_pull_hists.sh'}")
    print(f"Median-pull plot runner: {out_dir / 'plot_median_pull.sh'}")
    print(f"Apply k-factor: {args.apply_kfactor}")
    print(f"Apply LO xsec: {args.apply_lo_xsec}")
    print(f"Number of toys: {args.num_toys}")
    print(f"Toy seed: {args.toy_seed}")
    print(f"Toy seed mode: {args.toy_seed_mode}")
    print(f"Workspace mode: {args.workspace_mode}")
    print(f"Safe background functions: {args.safe_background_functions}")
    print(f"Dimensionless Dijet: {args.dimensionless_dijet}")
    print(f"Background basis: {args.background_basis}")
    print(f"Orthogonal Dijet pivot [GeV]: {args.orthogonal_dijet_pivot_gev}")
    print(f"Rawmapped Atlas2 minimum override: {args.rawmapped_atlas2_min}")
    if args.workspace_mode == "fixedmc":
        print(f"FixedMC truth model: {args.fixedmc_truth_model}")
        print(f"FixedMC events: {args.fixedmc_events}")
        if args.fixedmc_yields:
            print(f"FixedMC yields file: {args.fixedmc_yields}")
        print(f"FixedMC signal scale: {args.fixedmc_signal_scale}")
        print(f"FixedMC signal rate mode: {args.fixedmc_signal_rate_mode}")
        print(f"FixedMC signal fraction: {args.fixedmc_signal_fraction}")
        print(f"FixedMC signal constant: {args.fixedmc_signal_constant}")
        print(f"FixedMC signal rate overrides: {fixedmc_signal_rate_overrides}")
        print(f"FixedMC baseline: {args.fixedmc_baseline}")
        print(f"FixedMC debug simple: {args.fixedmc_debug_simple}")
        print(f"FixedMC debug multipdf: {args.fixedmc_debug_multipdf}")
        print(f"FixedMC multipdf models: {fixedmc_debug_models}")
        print(f"FixedMC debug no envelope: {args.fixedmc_debug_no_envelope}")
        print(f"FixedMC debug systematics: {args.fixedmc_debug_systematics}")
        print(f"FixedMC debug bins: {args.fixedmc_debug_bins}")
        print(f"FixedMC workspace prefit: {args.fixedmc_workspace_prefit}")
        print(f"FixedMC M2000 Dijet strategy: {args.fixedmc_m2000_dijet_strategy}")


if __name__ == "__main__":
    main()
