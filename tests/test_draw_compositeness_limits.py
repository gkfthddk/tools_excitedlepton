import math
import tempfile
import unittest
from pathlib import Path

from limit.draw_compositeness_limits import (
    LegacyManualPoint,
    LegacyPowerFit,
    LimitRow,
    TheoryPoint,
    ValidationError,
    append_legacy_manual_point,
    convert_limits,
    convert_limits_legacy_power,
    invert_legacy_power,
    invert_theory,
    load_legacy_power_fits,
    load_limit_rows,
    load_theory_points,
    validate_mass_theory,
)


def theory_for_mass(mass):
    return [
        TheoryPoint(mass, 2.0, 16.0, "Lambda2"),
        TheoryPoint(mass, 4.0, 1.0, "Lambda4"),
        TheoryPoint(mass, 8.0, 0.0625, "Lambda8"),
    ]


class CompositenessLimitTests(unittest.TestCase):
    def test_log_log_inversion_recovers_power_law(self):
        points = theory_for_mass(1000.0)
        converted = invert_theory(points, 4.0, mass_GeV=1000.0)
        self.assertTrue(math.isclose(converted, math.sqrt(8.0), rel_tol=1e-12))

    def test_no_extrapolation(self):
        points = theory_for_mass(1000.0)
        with self.assertRaisesRegex(ValidationError, "outside theory bracket"):
            invert_theory(points, 0.01, mass_GeV=1000.0)

    def test_legacy_power_inversion_reproduces_formula(self):
        fit = LegacyPowerFit(
            1000.0, 15495.0, -0.252, 0.0230125, 1.11625, 14,
            "Lambda_GeV=15495*sigma_fb^-0.252", "workbook chart4",
        )
        expected = 15495.0 * 0.1**-0.252 / 1000.0
        self.assertTrue(math.isclose(invert_legacy_power(fit, 0.1), expected))

    def test_legacy_power_marks_extrapolated_quantiles(self):
        fit = LegacyPowerFit(
            1000.0, 15495.0, -0.252, 0.1, 1.0, 14,
            "formula", "source",
        )
        limits = [
            LimitRow(1000.0, 0.05, 0.2, 0.3, 0.5, 2.0),
            LimitRow(2000.0, 0.05, 0.2, 0.3, 0.5, 2.0),
        ]
        second_fit = LegacyPowerFit(
            2000.0, 9851.7, -0.263, 0.1, 1.0, 14,
            "formula", "source",
        )
        rows, skipped = convert_limits_legacy_power(limits, [fit, second_fit])
        self.assertEqual(skipped, [])
        self.assertEqual(
            rows[0].extrapolated_values(), (True, False, False, False, True)
        )
        self.assertEqual(rows[0].conversion_method, "legacy_power_formula")

    def test_legacy_manual_6000_reuses_declared_5000_limit(self):
        fits = [
            LegacyPowerFit(1000.0, 15495.0, -0.252, 0.01, 2.0, 14, "f", "s"),
            LegacyPowerFit(5000.0, 1449.3, -0.354, 0.01, 2.0, 7, "f", "s"),
        ]
        limits = [
            LimitRow(1000.0, 0.05, 0.1, 0.2, 0.4, 0.8),
            LimitRow(5000.0, 0.05, 0.1, 0.2, 0.4, 0.8),
            LimitRow(6000.0, 0.06, 0.12, 0.24, 0.48, 0.96),
        ]
        rows, skipped = convert_limits_legacy_power(
            limits, fits, allow_partial=True
        )
        point = LegacyManualPoint(
            "eeg", 6000.0, 5000.0, 4.4, 3.6, 2.9, 2.3, 2.0, "legacy"
        )
        rows, skipped = append_legacy_manual_point(limits, rows, skipped, point)
        manual = rows[-1]
        self.assertTrue(manual.legacy_manual_point)
        self.assertEqual(manual.limit_source_mass_GeV, 5000.0)
        self.assertEqual(manual.exp_median_fb, 0.2)
        self.assertEqual(manual.lambda_median_TeV, 2.9)
        self.assertFalse(any(message.startswith("mass 6000") for message in skipped))

    def test_legacy_power_loader_validates_negative_exponent(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fits.csv"
            path.write_text(
                "mass_GeV,coefficient_GeV,exponent,sigma_fit_min_fb,"
                "sigma_fit_max_fb,fit_point_count,source_formula,source_label\n"
                "1000,15495,0.252,0.02,1.1,14,formula,source\n"
                "2000,9851.7,-0.263,0.01,0.8,14,formula,source\n"
            )
            with self.assertRaisesRegex(ValidationError, "finite negative"):
                load_legacy_power_fits(path)

    def test_nonmonotonic_theory_is_rejected(self):
        points = [
            TheoryPoint(1000.0, 2.0, 4.0, "a"),
            TheoryPoint(1000.0, 4.0, 5.0, "b"),
        ]
        with self.assertRaisesRegex(ValidationError, "strictly decrease"):
            validate_mass_theory(1000.0, points)

    def test_below_mass_points_are_opt_in(self):
        points = theory_for_mass(5000.0)
        with self.assertRaisesRegex(ValidationError, "valid region Lambda >= M"):
            validate_mass_theory(5000.0, points)

        retained = validate_mass_theory(
            5000.0, points, include_lambda_below_mass=True
        )
        self.assertEqual([point.lambda_TeV for point in retained], [2.0, 4.0, 8.0])

    def test_complete_conversion_preserves_reversed_lambda_order(self):
        limits = [
            LimitRow(1000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
            LimitRow(2000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
        ]
        theory = theory_for_mass(1000.0) + theory_for_mass(2000.0)
        rows, skipped = convert_limits(limits, theory)

        self.assertEqual(skipped, [])
        self.assertEqual(len(rows), 2)
        for row in rows:
            values = row.lambda_values()
            self.assertTrue(all(left >= right for left, right in zip(values, values[1:])))

    def test_partial_mode_skips_uncovered_mass(self):
        limits = [
            LimitRow(1000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
            LimitRow(2000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
            LimitRow(3000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
        ]
        theory = theory_for_mass(1000.0) + theory_for_mass(2000.0)
        rows, skipped = convert_limits(limits, theory, allow_partial=True)

        self.assertEqual([row.mass_GeV for row in rows], [1000.0, 2000.0])
        self.assertEqual(len(skipped), 1)
        self.assertIn("mass 3000", skipped[0])

    def test_conversion_can_retain_below_mass_band(self):
        limits = [
            LimitRow(5000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
            LimitRow(6000.0, 0.125, 0.25, 0.5, 1.0, 2.0),
        ]
        theory = theory_for_mass(5000.0) + theory_for_mass(6000.0)
        rows, skipped = convert_limits(
            limits, theory, include_lambda_below_mass=True
        )

        self.assertEqual(skipped, [])
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row.lambda_median_below_mstar for row in rows))
        self.assertTrue(all(row.lambda_band_enters_below_mstar for row in rows))

    def test_limit_csv_quantile_order_is_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "limits.csv"
            path.write_text(
                "mass,exp_m2s,exp_m1s,exp_median,exp_p1s,exp_p2s\n"
                "1000,1,2,4,3,8\n"
                "2000,1,2,4,6,8\n"
            )
            with self.assertRaisesRegex(ValidationError, "not ordered"):
                load_limit_rows(path)

    def test_normalized_theory_table_is_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "theory.tsv"
            path.write_text(
                "mass_GeV Lambda_TeV sigma_times_B_fb\n"
                "1000 2 16\n"
                "1000 4 1\n"
            )
            points = load_theory_points(path)
            self.assertEqual(len(points), 2)
            self.assertEqual(points[1].lambda_TeV, 4.0)

    def test_repository_curve_schema_is_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "theory.tsv"
            path.write_text(
                "curve mass_GeV sigma_times_B_fb\n"
                "LambdaEqMass 1000 100\n"
                "Lambda10 1000 1\n"
            )
            points = load_theory_points(path)
            self.assertEqual([point.lambda_TeV for point in points], [1.0, 10.0])

    def test_lo_only_table_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.tsv"
            path.write_text(
                "mass_GeV Lambda_GeV sigma_LO_fb sigma_LO_pb\n"
                "1000 10000 5.4 0.0054\n"
            )
            with self.assertRaisesRegex(ValidationError, "LO-only theory is not accepted"):
                load_theory_points(path)


if __name__ == "__main__":
    unittest.main()
    append_legacy_manual_point,
