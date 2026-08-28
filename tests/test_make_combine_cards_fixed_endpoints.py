import subprocess
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "limit" / "make_combine_cards_1718.sh"


def make_fake_combiner(path: Path) -> None:
    path.write_text(
        "#!/usr/bin/env python3\n"
        "import pathlib, sys\n"
        "print('imax 2')\n"
        "print('jmax 1')\n"
        "print('kmax *')\n"
        "for item in sys.argv[1:]:\n"
        "    _, filename = item.split('=', 1)\n"
        "    print(pathlib.Path(filename).read_text())\n"
    )
    path.chmod(0o755)


def run_builder(tmp_path: Path, fixed_endpoints: bool) -> str:
    input_dir = tmp_path / "input"
    output_dir = tmp_path / "output"
    input_dir.mkdir()
    for year in (2017, 2018):
        (input_dir / f"y{year}eeg_1000.txt").write_text("dummy nuisance lnN 1.01 -\n")
    combiner = tmp_path / "combineCards.py"
    make_fake_combiner(combiner)
    command = [
        str(SCRIPT),
        "--channel", "eeg",
        "--input-dir", str(input_dir),
        "--output-dir", str(output_dir),
        "--combine-cards", str(combiner),
        "--decorrelated-background",
    ]
    if fixed_endpoints:
        command.append("--fixed-background-endpoints")
    subprocess.run(command, check=True)
    return (output_dir / "combine_eeg_1000.txt").read_text()


def test_fixed_endpoint_option_omits_endpoint_flatparams(tmp_path):
    text = run_builder(tmp_path, fixed_endpoints=True)
    assert "vv_0_2017_eeg flatParam" not in text
    assert "atlas_0_2018_eeg flatParam" not in text
    assert "vv_1_2017_eeg    flatParam" in text
    assert "atlas_2_2018_eeg flatParam" in text


def test_default_preserves_legacy_floating_endpoints(tmp_path):
    text = run_builder(tmp_path, fixed_endpoints=False)
    assert "vv_0_2017_eeg    flatParam" in text
    assert "atlas_0_2018_eeg flatParam" in text
