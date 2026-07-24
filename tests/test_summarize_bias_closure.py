from pathlib import Path

from summarize_bias_closure import InputSpec, canonical_files, good_status, median, parse_input


def test_good_status_uses_encoded_minimizer_component():
    assert good_status(0)
    assert good_status(300)
    assert not good_status(-1)
    assert not good_status(1)
    assert not good_status(301)


def test_median_handles_odd_even_and_empty_inputs():
    assert median([3.0, 1.0, 2.0]) == 2.0
    assert median([1.0, 3.0]) == 2.0
    assert str(median([])) == "nan"


def test_parse_input_keeps_colons_out_of_setup_path():
    spec = parse_input("dijet:18edijet:setup")
    assert spec == InputSpec("dijet", "18edijet", Path("setup"))


def test_canonical_files_exclude_stage_diagnostics(tmp_path):
    fitdiag = tmp_path / "fitdiag"
    fitdiag.mkdir()
    canonical = fitdiag / "fitDiagnostics18edijet2sM250VV.root"
    canonical.touch()
    (fitdiag / "fitDiagnostics18edijet2sM250VV_stage1.root").touch()
    (fitdiag / "fitDiagnostics18evv2sM250VV.root").touch()

    files = canonical_files(InputSpec("dijet", "18edijet", tmp_path))
    assert files == [(canonical, 2, 250, "VV")]
