import csv

from limit.validate_v6_background_model import merge_audit_parts, validate_report


def test_merge_audit_parts_builds_complete_report(tmp_path):
    parts = tmp_path / "parts"
    parts.mkdir()
    fields = ["suffix", "mass", "model", "atlas2_min", "status"]
    for mass in (250, 500):
        path = parts / f"2017e_{mass}.tsv"
        with path.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
            writer.writeheader()
            for model in ("dijet", "vv", "atlas"):
                writer.writerow(
                    {
                        "suffix": "2017_eeg",
                        "mass": mass,
                        "model": model,
                        "atlas2_min": 0.2,
                        "status": "ok",
                    }
                )

    output = tmp_path / "audit.tsv"
    merge_audit_parts(parts, output, ["2017e"], {250, 500})
    validate_report(output, ["2017e"], {250, 500})
    assert len(list(csv.DictReader(output.open(), delimiter="\t"))) == 6
