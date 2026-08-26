import unittest

from limit.draw_limits import (
    build_source_segments,
    merge_limit_records,
    parse_required_masses,
    theory_curve_label,
    validate_expected_pairs,
)


class MixedLimitSourceTests(unittest.TestCase):
    def test_primary_is_used_through_cutoff_and_supplemental_above(self):
        primary = {
            250: {"pairs": [(0.5, 1.0)], "path": "primary250.root"},
            5000: {"pairs": [(0.5, 2.0)], "path": "primary5000.root"},
            5500: {"pairs": [(0.5, 99.0)], "path": "primary5500.root"},
        }
        supplemental = {
            5000: {"pairs": [(0.5, 88.0)], "path": "supplemental5000.root"},
            5500: {"pairs": [(0.5, 3.0)], "path": "supplemental5500.root"},
            6000: {"pairs": [(0.5, 4.0)], "path": "supplemental6000.root"},
        }
        merged, sources = merge_limit_records(primary, supplemental, 5000)
        self.assertEqual(sorted(merged), [250, 5000, 5500, 6000])
        self.assertEqual(merged[5000]["path"], "primary5000.root")
        self.assertEqual(merged[5500]["path"], "supplemental5500.root")
        self.assertEqual(sources[5000], "primary")
        self.assertEqual(sources[5500], "supplemental")

    def test_required_mass_parser_rejects_duplicates_and_nonintegers(self):
        self.assertEqual(parse_required_masses("250, 5000,5500,6000"), [250, 5000, 5500, 6000])
        with self.assertRaisesRegex(ValueError, "unique positive"):
            parse_required_masses("250,250")
        with self.assertRaisesRegex(ValueError, "integer list"):
            parse_required_masses("250,5.5")

    def test_cutoff_must_be_positive(self):
        with self.assertRaisesRegex(ValueError, "must be positive"):
            merge_limit_records({}, {}, 0)

    def test_expected_quantiles_must_be_finite_and_ordered(self):
        valid = [(0.025, 1.0), (0.16, 2.0), (0.5, 3.0), (0.84, 4.0), (0.975, 5.0)]
        self.assertEqual(validate_expected_pairs(valid), [1.0, 2.0, 3.0, 4.0, 5.0])
        with self.assertRaisesRegex(ValueError, "strictly ordered"):
            validate_expected_pairs([(q, 1.0) for q, _ in valid])
        with self.assertRaisesRegex(ValueError, "not all finite"):
            validate_expected_pairs([(q, float("nan") if q == 0.5 else value) for q, value in valid])

    def test_dataset_segments_can_be_disconnected_or_connected(self):
        masses = [5000, 5500, 6000]
        sources = {5000: "primary", 5500: "supplemental", 6000: "supplemental"}
        self.assertEqual(build_source_segments(masses, sources), [(0, 1), (1, 3)])
        self.assertEqual(
            build_source_segments(masses, sources, connect_sources=True), [(0, 3)]
        )

    def test_legacy_theory_labels_include_channel_specific_equal_mass_curve(self):
        self.assertEqual(
            theory_curve_label("LambdaEqMass", r"e^{\star}"),
            r"Theory ($\Lambda=M_{e^{\star}}$, NLO)",
        )
        self.assertEqual(
            theory_curve_label("Lambda25", r"e^{\star}"),
            r"Theory ($\Lambda=25$ TeV, NLO)",
        )


if __name__ == "__main__":
    unittest.main()
