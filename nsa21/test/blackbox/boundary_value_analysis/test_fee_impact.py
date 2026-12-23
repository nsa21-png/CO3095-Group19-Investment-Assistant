"""NED-02 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input or output  Boundary  Below   At     Above
annual_fee       0         -0.01   0      0.01
annual_fee       10        9.99    10     10.01
other_fee        0         -0.01   0      0.01
other_fee        10        9.99    10     10.01
years            1         0       1      2
years            60        59      60     61
cost_percent     5         4.99    5      5.01
cost_percent     15        14.99   -      15.01

A cost of exactly 15% cannot be reached with fees of two decimal places
in the example used, so only the values either side are tested.
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_rejected(self, *inputs):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            fee_impact(*inputs)

    def test_annual_fee_limits(self):
        """Expected: 10500.00 less the fee, ValueError outside 0 to 10."""
        self.assert_rejected(1000, 0, 5, 1, -0.01, 1)
        self.assert_rejected(1000, 0, 5, 1, 10.01, 1)
        cases = [(0, 10500), (0.01, 10498.95), (9.99, 9451.05), (10, 9450)]
        for fee, expected in cases:
            with self.subTest(fee=fee):
                result = fee_impact(10000, 0, 5, 1, fee, 1)
                self.assertAlmostEqual(
                    expected, result["value_with_fee"], places=2)

    def test_other_fee_limits(self):
        """Expected: 10500.00 less the fee, ValueError outside 0 to 10."""
        self.assert_rejected(1000, 0, 5, 1, 1, -0.01)
        self.assert_rejected(1000, 0, 5, 1, 1, 10.01)
        cases = [(0, 10500), (0.01, 10498.95), (9.99, 9451.05), (10, 9450)]
        for fee, expected in cases:
            with self.subTest(fee=fee):
                result = fee_impact(10000, 0, 5, 1, 1, fee)
                self.assertAlmostEqual(
                    expected, result["value_with_other_fee"], places=2)

    def test_years_limits(self):
        """Expected: values below, ValueError for 0 and 61 years."""
        self.assert_rejected(1000, 0, 5, 0, 1, 0)
        self.assert_rejected(1000, 0, 5, 61, 1, 0)
        cases = [(1, 1039.50), (2, 1080.56), (59, 9832.07), (60, 10220.44)]
        for years, expected in cases:
            with self.subTest(years=years):
                result = fee_impact(1000, 0, 5, years, 1, 0)
                self.assertAlmostEqual(
                    expected, result["value_with_fee"], places=2)

    def test_low_to_medium_impact(self):
        """Expected: low at 4.99%, medium at 5% and 5.01%."""
        cases = [(4.99, "low"), (5, "medium"), (5.01, "medium")]
        for fee, expected in cases:
            with self.subTest(fee=fee):
                result = fee_impact(10000, 0, 5, 1, fee, 0)
                self.assertAlmostEqual(fee, result["cost_percent"], places=2)
                self.assertEqual(expected, result["impact"])

    def test_medium_to_high_impact(self):
        """Expected: medium at 14.99%, high at 15.01%."""
        cases = [(7.80, 14.99, "medium"), (7.81, 15.01, "high")]
        for fee, percent, expected in cases:
            with self.subTest(fee=fee):
                result = fee_impact(10000, 0, 0, 2, fee, 0)
                self.assertAlmostEqual(
                    percent, result["cost_percent"], places=2)
                self.assertEqual(expected, result["impact"])


if __name__ == "__main__":
    unittest.main()
