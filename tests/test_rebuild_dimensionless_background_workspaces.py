import math

from limit.rebuild_dimensionless_background_workspaces import (
    analytic_log_density,
    background_model_specs,
    domain_corner_audit,
    fit_start_points,
    parameter_bound_fractions,
    replace_parameter_names,
)


def test_mass1000_configuration_matches_validated_p7p5_macro():
    dijet, vv, atlas = background_model_specs(1000)

    assert "0.000576923076923" in dijet.formula
    assert dijet.parameters[0].initial == pytest_approx(-2.158021, abs=5e-7)
    assert dijet.parameters[0].minimum == -16.1
    assert dijet.parameters[0].maximum == 11.8
    assert dijet.parameters[1].initial == pytest_approx(-1.128, abs=5e-7)
    assert dijet.parameters[1].minimum == -1.9
    assert dijet.parameters[1].maximum == -0.3

    assert "0.0769230769231" in vv.formula
    assert vv.parameters[0].constant
    assert vv.parameters[0].initial == 10.0
    assert vv.parameters[1].initial == pytest_approx(9.907755, abs=5e-7)
    assert vv.parameters[1].minimum == -16.908
    assert vv.parameters[1].maximum == 37.631
    assert vv.parameters[2].minimum == -0.5
    assert vv.parameters[2].maximum == 2.0

    assert atlas.parameters[0].constant
    assert atlas.parameters[1].initial == pytest_approx(12.815511, abs=5e-7)
    assert atlas.parameters[1].minimum == -9.237
    assert atlas.parameters[1].maximum == 26.868
    assert atlas.parameters[2].minimum == 0.2
    assert atlas.parameters[2].maximum == 1.8


def test_2018e_candidate_atlas2_lower_bound_is_explicit():
    atlas = background_model_specs(1000, atlas2_min=-0.2)[2]

    assert atlas.parameters[2].minimum == -0.2
    assert atlas.parameters[2].maximum == 1.8


def test_atlas2_lower_bound_must_remain_below_seed():
    import pytest

    with pytest.raises(ValueError, match="below the Atlas seed"):
        background_model_specs(1000, atlas2_min=1.0)


def test_parameter_suffixing_is_year_channel_specific():
    dijet = background_model_specs(1000)[0]
    formula = replace_parameter_names(dijet.formula, "2017_mmg", dijet.parameters)

    assert "dijet_0_2017_mmg" in formula
    assert "dijet_1_2017_mmg" in formula
    assert "dijet_0+dijet_1" not in formula


def test_mass750_candidate_uses_general_dijet_bounds():
    dijet = background_model_specs(750)[0]
    p0, p1 = dijet.parameters

    assert p0.minimum == -16.1
    assert p0.maximum == 11.8
    assert p1.minimum == -1.9
    assert p1.maximum == -0.3


def test_all_mass_grid_domain_corners_are_finite():
    masses = list(range(250, 5001, 250)) + [5500, 6000]
    for mass in masses:
        for spec in background_model_specs(mass):
            ok, minimum, maximum = domain_corner_audit(spec, mass, 7.5)
            assert ok, (mass, spec.name)
            assert math.isfinite(minimum)
            assert math.isfinite(maximum)
            assert minimum < maximum


def test_analytic_log_density_rejects_outside_dimensionless_domain():
    values = {"vv_0": 10.0, "vv_1": 1.0, "vv_2": 0.5}
    assert math.isnan(analytic_log_density("vv", 1000, 0.0, values, 7.5))
    assert math.isnan(analytic_log_density("vv", 1000, 13000.0, values, 7.5))


def test_parameter_bound_fractions_excludes_fixed_parameters():
    class Variable:
        def __init__(self, value):
            self.value = value

        def getVal(self):
            return self.value

    specs = background_model_specs(1000)[1].parameters
    fractions = parameter_bound_fractions(
        [Variable(10.0), Variable(0.0), Variable(1.5)], specs
    )
    assert set(fractions) == {"vv_1", "vv_2"}
    assert fractions["vv_2"] == pytest_approx(0.2)


def test_curvature_models_receive_deterministic_multistarts():
    dijet, vv, atlas = background_model_specs(1000)
    assert len(fit_start_points(dijet.parameters)) == 1
    assert len(fit_start_points(vv.parameters)) == 4
    assert len(fit_start_points(atlas.parameters)) == 3
    assert [point[2] for point in fit_start_points(vv.parameters)[1:]] == [
        pytest_approx(-0.25),
        pytest_approx(0.75),
        pytest_approx(1.75),
    ]


def pytest_approx(value, **kwargs):
    import pytest

    return pytest.approx(value, **kwargs)
