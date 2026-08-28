import pytest
from pathlib import Path
from utils.workspace_builder import ORTHOGONAL_DIJET_PIVOT_GEV, build_macro, parse_fixedmc_yields

def test_parse_fixedmc_yields_valid(tmp_path):
    """Test with a standard valid file including comments and empty lines."""
    yields_file = tmp_path / "yields.txt"
    content = (
        "# Yields for fixed MC\n"
        "250 423\n"
        "500 120\n"
        "\n"
        "  # Indented comment\n"
        "750 85.6\n"  # Should be rounded to 86
        "1000 50.4\n" # Should be rounded to 50
        " 1250  40 \n" # Extra spaces
    )
    yields_file.write_text(content)

    expected = {
        250: 423,
        500: 120,
        750: 86,
        1000: 50,
        1250: 40
    }

    assert parse_fixedmc_yields(yields_file) == expected

def test_parse_fixedmc_yields_empty(tmp_path):
    """Test with an empty file or a file with only comments."""
    yields_file = tmp_path / "empty.txt"
    yields_file.write_text("# Just comments\n\n   \n")

    assert parse_fixedmc_yields(yields_file) == {}

def test_parse_fixedmc_yields_insufficient_parts(tmp_path):
    """Test that lines with less than 2 parts are skipped."""
    yields_file = tmp_path / "incomplete.txt"
    content = (
        "250 423\n"
        "500\n"      # Only one part
        " \n"        # Empty
        "750 86\n"
    )
    yields_file.write_text(content)

    expected = {
        250: 423,
        750: 86
    }

    assert parse_fixedmc_yields(yields_file) == expected

def test_parse_fixedmc_yields_invalid_numeric(tmp_path):
    """Test that invalid numeric values raise ValueError."""
    yields_file = tmp_path / "invalid.txt"
    yields_file.write_text("mass yield\n") # Non-numeric

    with pytest.raises(ValueError):
        parse_fixedmc_yields(yields_file)

def test_parse_fixedmc_yields_float_mass(tmp_path):
    """Test that floating point mass is handled correctly (cast to int)."""
    yields_file = tmp_path / "float_mass.txt"
    yields_file.write_text("250.0 100\n250.9 200\n")

    # int(float("250.0")) -> 250
    # int(float("250.9")) -> 250 (truncation by int())
    # So 250 will be overwritten by 200

    expected = {
        250: 200
    }

    assert parse_fixedmc_yields(yields_file) == expected


def test_analysis_signal_uses_overflow_safe_crystal_ball():
    macro = build_macro(
        "18",
        "Estar",
        500,
        (98.9525, 940.693, 65.8735, -0.0791796, 196.886),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="dijet",
        fixedmc_debug_multipdf=True,
    )

    assert 'mllg.setBins(2048,"cache")' in macro
    assert 'RooGenericPdf cb("cb","overflow-safe Crystal Ball"' in macro
    assert "RooCBShape cb(" not in macro
    assert "Non-finite or empty signal PDF for mass 500" in macro


def test_rawmapped_250_500_applies_at_500():
    macro = build_macro(
        "18",
        "Estar",
        500,
        (98.9525, 940.693, 65.8735, -0.0791796, 196.886),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="dijet",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_250_500",
    )

    assert 'RooRealVar vv_0("vv_0","vv_0",10);' in macro
    assert "vv_0.setConstant(true);" in macro
    assert 'RooRealVar atlas_0("atlas_0","atlas_0",10);' in macro
    assert "atlas_0.setConstant(true);" in macro
    assert "exp(-(vv_1*log((mllg/13000.)/0.0384615384615)" in macro


def test_rawmapped_fixed_endpoint_applies_at_1000():
    macro = build_macro(
        "18",
        "Estar",
        1000,
        (98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="dijet",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint",
    )

    assert "vv_0.setConstant(true);" in macro
    assert "atlas_0.setConstant(true);" in macro
    assert "exp(-(vv_1*log((mllg/13000.)/0.0769230769231)" in macro


def test_rawmapped_fixed_endpoint_orthodijet_repivots_only_dijet():
    macro = build_macro(
        "18",
        "Estar",
        2000,
        (98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="dijet",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
    )

    dijet_pivot = ORTHOGONAL_DIJET_PIVOT_GEV / 13000.0
    mass_pivot = 2000.0 / 13000.0
    assert f"dijet_1*log((mllg/13000.)/{dijet_pivot:.12g})" in macro
    assert f"vv_1*log((mllg/13000.)/{mass_pivot:.12g})" in macro
    assert "vv_0.setConstant(true);" in macro
    assert "atlas_0.setConstant(true);" in macro


def test_orthodijet_accepts_custom_pivot_and_preserves_default():
    assert ORTHOGONAL_DIJET_PIVOT_GEV == 7.5
    common = dict(
        year="18",
        channel="Estar",
        mass=2000,
        params=(98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
        data_path="unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="vv",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
    )
    default_macro = build_macro(**common)
    custom_macro = build_macro(**common, orthogonal_dijet_pivot_gev=8.0)

    default_pivot = ORTHOGONAL_DIJET_PIVOT_GEV / 13000.0
    custom_pivot = 8.0 / 13000.0
    assert f"dijet_1*log((mllg/13000.)/{default_pivot:.12g})" in default_macro
    assert f"dijet_1*log((mllg/13000.)/{custom_pivot:.12g})" in custom_macro
    assert default_macro != custom_macro


def test_orthodijet_rejects_nonpositive_pivot():
    with pytest.raises(ValueError, match="finite and positive"):
        build_macro(
            "18",
            "Estar",
            2000,
            (98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
            "unused.root",
            workspace_mode="fixedmc",
            fixedmc_truth_model="vv",
            fixedmc_debug_multipdf=True,
            safe_background_functions=True,
            dimensionless_dijet=True,
            background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
            orthogonal_dijet_pivot_gev=0.0,
        )


def test_750_dijet_uses_general_mass_bounds():
    macro = build_macro(
        "18",
        "Estar",
        750,
        (98.5, 1182.09, 71.3152, -0.0771265, 192.701),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="dijet",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
    )

    assert 'RooRealVar dijet_1("dijet_1","dijet_1",-1.128000,-1.9,-0.3);' in macro
    assert 'RooRealVar dijet_0("dijet_0","dijet_0",-2.158021,-16.1,11.8);' in macro
    assert 'dijet_1","dijet_1",-1.128000,-1.6,-0.6' not in macro


def test_rawmapped_atlas2_min_override_is_explicit_and_preserves_default():
    common = dict(
        year="18",
        channel="Estar",
        mass=1000,
        params=(98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
        data_path="unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="atlas",
        fixedmc_debug_multipdf=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
    )
    default_macro = build_macro(**common)
    candidate_macro = build_macro(**common, rawmapped_atlas2_min=-0.2)

    assert 'RooRealVar atlas_2("atlas_2","atlas_2",1.000000,0.200,1.800);' in default_macro
    assert 'RooRealVar atlas_2("atlas_2","atlas_2",1.000000,-0.200,1.800);' in candidate_macro


def test_rawmapped_atlas2_min_override_requires_fixed_endpoint_basis():
    with pytest.raises(ValueError, match="requires a dimensionless rawmapped"):
        build_macro(
            "18",
            "Estar",
            1000,
            (98.9148, 1470.83, 78.3691, -0.0791705, 204.119),
            "unused.root",
            workspace_mode="fixedmc",
            fixedmc_truth_model="atlas",
            fixedmc_debug_multipdf=True,
            rawmapped_atlas2_min=-0.2,
        )


def test_validated_fixedmc_generation_semantics_apply_to_muon_channel():
    macro = build_macro(
        "17",
        "Mustar",
        250,
        (98.0, 630.0, 50.0, -0.08, 150.0),
        "unused.root",
        workspace_mode="fixedmc",
        fixedmc_truth_model="vv",
        fixedmc_events=123,
        fixedmc_use_old_230614_settings=True,
        safe_background_functions=True,
        dimensionless_dijet=True,
        background_basis="dimensionless_rawmapped_fixed_endpoint_orthodijet",
    )

    assert "RooDataSet *data = vv2.generate(mllg,659);" in macro
    assert 'RooRealVar norm("roomultipdf_norm","Number of background events",500,0,1000);' in macro
