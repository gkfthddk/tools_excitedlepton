from pathlib import Path

from make_bias_setup import build_mass_test_script
from utils.datacard_builder import (
    build_condor_jobs,
    build_condor_submit,
    build_fitdiag_condor_job_script,
    build_fitdiag_condor_submit,
    build_fitdiag_jobs,
    derive_toy_seed,
)


def test_condor_fitdiag_uses_strategy0_by_default_for_m2000_dijet_fixed_fit():
    script = build_fitdiag_condor_job_script(
        "datacards",
        100,
        debug_rmin_zero=True,
    )

    assert 'if [[ "${MASS}" == "2000" && "${LABEL}" == "Dijet" ]]; then' in script
    assert 'FIT_STRATEGY_ARGS="--cminDefaultMinimizerStrategy=0"' in script
    assert 'run_fitdiag_once 0 "${FITDIAG_LOG}" "${FIT_STRATEGY_ARGS}"' in script
    assert "--robustHesse" not in script


def test_mass_test_script_matches_m2000_dijet_strategy_rule():
    script = build_mass_test_script(
        "18",
        "Estar",
        "18e",
        "fixedmc",
        "dijet",
        False,
        False,
        True,
        ["dijet", "vv", "atlas"],
        False,
        100,
        True,
    )

    assert 'if [[ "${MASS}" == "2000" && "$1" == "Dijet" ]]; then' in script
    assert '--cminDefaultMinimizerStrategy="$(fit_strategy Dijet)"' in script
    assert '--cminDefaultMinimizerStrategy="$(fit_strategy VV)"' in script
    assert '--cminDefaultMinimizerStrategy="$(fit_strategy Atlas)"' in script
    assert '--cminDefaultMinimizerStrategy="$(fit_strategy Envelope)"' in script


def test_conditioning_ab_can_force_strategy1_at_m2000():
    condor_script = build_fitdiag_condor_job_script(
        "datacards",
        100,
        debug_rmin_zero=True,
        m2000_dijet_strategy=1,
    )
    mass_script = build_mass_test_script(
        "18",
        "Estar",
        "18e",
        "fixedmc",
        "dijet",
        False,
        False,
        True,
        ["dijet", "vv", "atlas"],
        False,
        100,
        True,
        m2000_dijet_strategy=1,
    )

    assert 'FIT_STRATEGY_ARGS="--cminDefaultMinimizerStrategy=1"' in condor_script
    assert 'printf "1"' in mass_script


def test_per_job_toy_seeds_are_reproducible_and_job_specific():
    seed = derive_toy_seed(910018, "18e", "dijet", 250, 0, "per-job")

    assert seed == derive_toy_seed(910018, "18e", "dijet", 250, 0, "per-job")
    assert 1 <= seed <= 900_000_000
    assert seed != derive_toy_seed(910018, "18e", "dijet", 250, 1, "per-job")
    assert seed != derive_toy_seed(910018, "18e", "vv", 250, 0, "per-job")
    assert seed != derive_toy_seed(910018, "18e", "dijet", 500, 0, "per-job")
    assert derive_toy_seed(910018, "18e", "dijet", 250, 0, "fixed") == 910018


def test_condor_toy_and_fitdiag_jobs_share_the_derived_toy_seed():
    toy_line = build_condor_jobs(
        "18e",
        [250],
        debug_truth_model="dijet",
        debug_multipdf_models=["dijet", "vv", "atlas"],
        toy_seed=910018,
        toy_seed_mode="per-job",
    ).splitlines()[0]
    fit_lines = build_fitdiag_jobs(
        "18e",
        [250],
        debug_truth_model="dijet",
        debug_multipdf_models=["dijet", "vv", "atlas"],
        toy_seed=910018,
        toy_seed_mode="per-job",
    ).splitlines()
    toy_seed = toy_line.split()[-1]

    assert len(toy_line.split()) == 6
    assert len(fit_lines) == 12
    assert all(len(line.split()) == 7 for line in fit_lines)
    assert all(line.split()[-1] == toy_seed for line in fit_lines[:4])
    assert "$(SEED)" in build_condor_submit(Path("/tmp/example"))
    assert "$(SEED)" in build_fitdiag_condor_submit(Path("/tmp/example"))


def test_fitdiag_condor_reads_seed_from_the_job_row():
    script = build_fitdiag_condor_job_script("datacards", 100)

    assert 'SEED="$7"' in script
    assert '.mH120.${SEED}.root' in script
