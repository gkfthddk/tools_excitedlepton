import hashlib
import tempfile
import unittest
from pathlib import Path

from limit.inventory_legacy_2016_cards import COMMON_MASSES_GEV, inventory_cards, write_manifest

from limit.prepare_full_run2_combination import (
    ManifestEntry,
    PolicyEntry,
    ValidationError,
    _replace_kmax_with_wildcard,
    build_nuisance_edits,
    load_manifest,
    parse_nuisances,
    rewrite_luminosity_nuisances,
    validate_coverage,
)


def write_card(path: Path, nuisance_lines: str = "") -> None:
    path.write_text(
        "imax 1\n"
        "jmax 1\n"
        "kmax *\n"
        "bin bin1\n"
        "observation 0\n"
        "bin bin1 bin1\n"
        "process signal background\n"
        "process 0 1\n"
        "rate 1 1\n"
        f"{nuisance_lines}"
    )


def policy(entry: PolicyEntry):
    return {(entry.channel, entry.nuisance_2016, entry.nuisance_1718): entry}


class FullRun2PreparationTests(unittest.TestCase):
    def test_different_name_still_requires_explicit_policy(self):
        with self.assertRaisesRegex(ValidationError, "lack an explicit policy"):
            build_nuisance_edits(
                "eeg", {"signal_pdf": "lnN"}, {"pdf_2017": "lnN"}, {}
            )

    def test_2016_only_nuisance_can_be_explicitly_independent(self):
        entry = PolicyEntry(
            "eeg", "stat_prompt", "", "independent", "", "2016 counting background"
        )
        edits = build_nuisance_edits(
            "eeg", {"stat_prompt": "lnN"}, {"pdf_2017": "lnN"}, policy(entry)
        )
        self.assertEqual(edits, ())

    def test_recovered_inventory_uses_only_common_grid_and_is_not_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("2016e", "2016m"):
                (root / directory).mkdir()
                for mass in COMMON_MASSES_GEV:
                    write_card(
                        root / directory / f"datacard_m{mass}.txt",
                        "lumi lnN 1.025 -\n",
                    )
            cards = inventory_cards(root)
            self.assertEqual(len(cards), 2 * len(COMMON_MASSES_GEV))
            self.assertEqual(max(card.mass_GeV for card in cards), 5000)

            manifest = root / "recovered.tsv"
            write_manifest(cards, manifest, "legacy-review", 35.9)
            self.assertIn("\trecovered\n", manifest.read_text())
            with self.assertRaisesRegex(ValidationError, "must be 'validated'"):
                load_manifest(manifest, 35.9, 0.05)

    def test_manifest_requires_exact_hash_and_validated_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            card = root / "card.txt"
            write_card(card)
            digest = hashlib.sha256(card.read_bytes()).hexdigest()
            manifest = root / "manifest.tsv"
            manifest.write_text(
                "channel\tmass_GeV\tcard_path\tsha256\tanalysis_id\t"
                "luminosity_fb\tverification_status\n"
                f"eeg\t250\t{card}\t{digest}\tCMS-EXO-18-004\t35.9\tdraft\n"
            )
            with self.assertRaisesRegex(ValidationError, "must be 'validated'"):
                load_manifest(manifest, 35.9, 0.05)

            manifest.write_text(
                "channel\tmass_GeV\tcard_path\tsha256\tanalysis_id\t"
                "luminosity_fb\tverification_status\n"
                f"eeg\t250\t{card}\t{'0' * 64}\tCMS-EXO-18-004\t35.9\tvalidated\n"
            )
            with self.assertRaisesRegex(ValidationError, "SHA-256 mismatch"):
                load_manifest(manifest, 35.9, 0.05)

    def test_provisional_manifest_requires_explicit_status_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            card = root / "card.txt"
            write_card(card)
            digest = hashlib.sha256(card.read_bytes()).hexdigest()
            manifest = root / "manifest.tsv"
            manifest.write_text(
                "channel\tmass_GeV\tcard_path\tsha256\tanalysis_id\t"
                "luminosity_fb\tverification_status\n"
                f"eeg\t250\t{card}\t{digest}\tworkflow-test\t35.9\tprovisional\n"
            )
            with self.assertRaisesRegex(ValidationError, "must be 'validated'"):
                load_manifest(manifest, 35.9, 0.05)
            loaded = load_manifest(
                manifest, 35.9, 0.05, required_status="provisional"
            )
            self.assertEqual(loaded[("eeg", 250)].verification_status, "provisional")

    def test_card_parser_finds_supported_nuisances(self):
        with tempfile.TemporaryDirectory() as tmp:
            card = Path(tmp) / "card.txt"
            write_card(card, "lumi lnN 1.02 -\nscale param 0 1\nindex discrete\n")
            self.assertEqual(
                parse_nuisances(card),
                {"lumi": "lnN", "scale": "param", "index": "discrete"},
            )

    def test_missing_shape_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            card = Path(tmp) / "card.txt"
            write_card(card)
            card.write_text(
                "shapes * * missing.root workspace:$PROCESS\n" + card.read_text()
            )
            with self.assertRaisesRegex(ValidationError, "referenced shape file does not exist"):
                parse_nuisances(card)

    def test_same_name_collision_requires_policy(self):
        with self.assertRaisesRegex(ValidationError, "lack an explicit policy"):
            build_nuisance_edits("eeg", {"lumi": "lnN"}, {"lumi": "lnN"}, {})

    def test_explicit_same_name_correlation_needs_no_edit(self):
        entry = PolicyEntry("eeg", "lumi", "lumi", "correlated", "", "common source")
        edits = build_nuisance_edits(
            "eeg", {"lumi": "lnN"}, {"lumi": "lnN"}, policy(entry)
        )
        self.assertEqual(edits, ())

    def test_different_names_can_be_correlated_with_scoped_edit(self):
        entry = PolicyEntry(
            "eeg", "photon_id_2016", "phoid_2017", "correlated", "", "common calibration"
        )
        edits = build_nuisance_edits(
            "eeg",
            {"photon_id_2016": "lnN"},
            {"phoid_2017": "lnN"},
            policy(entry),
        )
        self.assertEqual(
            edits,
            ("nuisance edit rename * run2016.* photon_id_2016 phoid_2017",),
        )

    def test_same_name_can_be_explicitly_decorrelated(self):
        entry = PolicyEntry(
            "mmg", "trigger", "trigger", "uncorrelated", "trigger_2016", "independent eras"
        )
        edits = build_nuisance_edits(
            "mmg", {"trigger": "lnN"}, {"trigger": "lnN"}, policy(entry)
        )
        self.assertEqual(
            edits,
            ("nuisance edit rename * run2016.* trigger trigger_2016",),
        )

    def test_unsafe_param_decorrelation_is_rejected(self):
        entry = PolicyEntry(
            "eeg", "scale", "scale", "uncorrelated", "scale_2016", "separate models"
        )
        with self.assertRaisesRegex(ValidationError, "scoped rename of param"):
            build_nuisance_edits(
                "eeg", {"scale": "param"}, {"scale": "param"}, policy(entry)
            )

    def test_nuisance_type_mismatch_is_rejected(self):
        entry = PolicyEntry("eeg", "eff", "eff", "correlated", "", "same source")
        with self.assertRaisesRegex(ValidationError, "type mismatch"):
            build_nuisance_edits(
                "eeg", {"eff": "lnN"}, {"eff": "shape"}, policy(entry)
            )

    def test_mass_subset_requires_explicit_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            card = root / "card.txt"
            write_card(card)
            entry = ManifestEntry(
                "eeg", 250, card, hashlib.sha256(card.read_bytes()).hexdigest(),
                "CMS-EXO-18-004", 35.9, "validated"
            )
            manifest = {("eeg", 250): entry}
            cards_1718 = {("eeg", 250): card, ("eeg", 500): card}
            with self.assertRaisesRegex(ValidationError, "mass-grid mismatch"):
                validate_coverage(manifest, cards_1718)
            validate_coverage(manifest, cards_1718, allow_mass_subset=True)

    def test_kmax_is_made_edit_safe(self):
        output = _replace_kmax_with_wildcard("imax 1\nkmax 12 number of nuisances\n")
        self.assertIn("kmax * number of nuisances", output)

    def test_2016_luminosity_is_replaced_by_exact_twiki_components(self):
        card = (
            "kmax 14\n"
            "lumi lnN 1.025 1.025 -\n"
            "pu lnN 1.010 1.010 -\n"
        )
        output = rewrite_luminosity_nuisances(card, "2016", "2016-card")
        self.assertNotIn("lumi lnN 1.025", output)
        self.assertIn("lumi_13TeV_1516_I", output)
        self.assertIn("1.0118  1.0118  -", output)
        self.assertIn("lumi_13TeV_151617_I", output)
        self.assertIn("1.0004  1.0004  -", output)
        self.assertIn("lumi_13TeV_15161718_I", output)
        self.assertIn("1.0035  1.0035  -", output)
        self.assertIn("pu lnN", output)

    def test_1718_luminosity_is_replaced_by_exact_twiki_components(self):
        card = (
            "lumi_2017 lnN 1.0222 - - -\n"
            "lumi_2018 lnN - - 1.0249 -\n"
            "pdf_2017 lnN 1.019 - - -\n"
            "lumi_cor1718 lnN 1.006 - 1.002 -\n"
        )
        output = rewrite_luminosity_nuisances(card, "1718", "1718-card")
        self.assertNotIn("lumi_2017", output)
        self.assertNotIn("lumi_2018", output)
        self.assertNotIn("lumi_cor1718", output)
        self.assertIn("lumi_13TeV_151617_I", output)
        self.assertIn("1.0055  -  -  -", output)
        self.assertIn("lumi_13TeV_15161718_I", output)
        self.assertIn("1.0061  -  1.0084  -", output)
        self.assertIn("pdf_2017 lnN", output)

    def test_luminosity_replacement_rejects_unexpected_source_values(self):
        with self.assertRaisesRegex(ValidationError, "refusing to apply"):
            rewrite_luminosity_nuisances(
                "lumi lnN 1.024 1.024 -\n", "2016", "2016-card"
            )

    def test_luminosity_replacement_rejects_missing_source_row(self):
        card = (
            "lumi_2017 lnN 1.0222 - - -\n"
            "lumi_2018 lnN - - 1.0249 -\n"
        )
        with self.assertRaisesRegex(ValidationError, "missing expected"):
            rewrite_luminosity_nuisances(card, "1718", "1718-card")

    def test_luminosity_replacement_rejects_an_extra_lumi_row(self):
        card = (
            "lumi lnN 1.025 1.025 -\n"
            "lumi_extra lnN 1.01 1.01 -\n"
        )
        with self.assertRaisesRegex(ValidationError, "risk double counting"):
            rewrite_luminosity_nuisances(card, "2016", "2016-card")


if __name__ == "__main__":
    unittest.main()
