import tempfile
import unittest
from pathlib import Path

from limit.prepare_legacy_v4_ab import (
    ValidationError,
    build_card,
    nuisance_lines,
    validate_cards,
)


def combined_card(signal_nuisances: str, lumi: str = "1.023") -> str:
    return f"""Combination of test cards
imax 2
jmax 1
kmax 16 number of nuisance parameters
shapes background y2017 old17.root workspace:roomultipdf
shapes data_obs y2017 old17.root workspace:data
shapes signal y2017 old17.root workspace:signal
shapes background y2018 old18.root workspace:roomultipdf
shapes data_obs y2018 old18.root workspace:data
shapes signal y2018 old18.root workspace:signal
bin y2017 y2018
observation -1 -1
bin y2017 y2017 y2018 y2018
process signal background signal background
process 0 1 0 1
rate 11.4 1 17.35 1
lumi_2017 lnN {lumi} - - -
lumi_2018 lnN - - 1.025 -
{signal_nuisances}
lumi_cor1718 lnN 1.006 - 1.002 -
dijet_0 flatParam
dijet_1 flatParam
vv_0 flatParam
vv_1 flatParam
vv_2 flatParam
atlas_0 flatParam
atlas_1 flatParam
atlas_2 flatParam
pdf_index discrete
"""


class LegacyV4ABPreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.legacy_ws = root / "legacy"
        self.final_ws = root / "final"
        for base in (self.legacy_ws, self.final_ws):
            for year in (2017, 2018):
                directory = base / f"{year}e"
                directory.mkdir(parents=True)
                (directory / f"workspace{str(year)[2:]}e250.root").touch()

        self.legacy = combined_card(
            "eg_scale_2017 lnN 1.01 - - -\n"
            "eg_scale_2018 lnN - - 1.01 -"
        )
        self.v4 = combined_card(
            "egm_res_2017 lnN 1.01 - - -\n"
            "egm_res_2018 lnN - - 1.01 -\n"
            "egm_scale_2017 param 0 1\n"
            "egm_scale_2018 param 0 1",
            lumi="1.0222",
        )

    def tearDown(self):
        self.temp.cleanup()

    def build_all(self):
        return {
            case: build_card(
                case,
                self.legacy,
                self.v4,
                channel="eeg",
                mass=250,
                legacy_workspace_base=self.legacy_ws,
                final_workspace_base=self.final_ws,
            )
            for case in ("ll", "fl", "fs", "fv")
        }

    def test_controlled_cases_validate(self):
        cards = self.build_all()
        validate_cards(cards, self.v4)
        self.assertIn(str(self.legacy_ws.resolve()), cards["ll"])
        self.assertIn(str(self.final_ws.resolve()), cards["fl"])
        self.assertNotIn("egm_scale_2017", cards["fl"])
        self.assertIn("egm_scale_2017 param 0 1", cards["fs"])
        self.assertIn("lumi_2017 lnN 1.023", cards["fs"])
        self.assertIn("lumi_2017 lnN 1.0222", cards["fv"])

    def test_ll_and_fl_have_identical_nuisances(self):
        cards = self.build_all()
        self.assertEqual(nuisance_lines(cards["ll"]), nuisance_lines(cards["fl"]))

    def test_rate_change_is_rejected(self):
        cards = self.build_all()
        cards["fv"] = cards["fv"].replace("rate 11.4 1 17.35 1", "rate 12 1 17.35 1")
        with self.assertRaisesRegex(ValidationError, "rates differ"):
            validate_cards(cards, self.v4)


if __name__ == "__main__":
    unittest.main()
