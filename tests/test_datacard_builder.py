from make_bias_setup import build_mass_test_script
from utils.datacard_builder import build_fitdiag_condor_job_script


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
