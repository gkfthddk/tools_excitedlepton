import math
import tempfile
import unittest
from pathlib import Path

from limit.draw_compositeness_limits import (
    LimitRow,
    TheoryPoint,
    ValidationError,
    convert_limits,
    invert_theory,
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

    def test_nonmonotonic_theory_is_rejected(self):
        points = [
            TheoryPoint(1000.0, 2.0, 4.0, "a"),
            TheoryPoint(1000.0, 4.0, 5.0, "b"),
        ]
        with self.assertRaisesRegex(ValidationError, "strictly decrease"):
            validate_mass_theory(1000.0, points)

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
