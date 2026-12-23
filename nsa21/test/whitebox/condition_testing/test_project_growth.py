"""NED-01 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the three combined decisions.

Decision  Condition          True case      False case
D3        lump_sum == 0      C1             C2
D3        contribution == 0  C2             C1
D4        rate <= -100       C4             C5
D4        rate > 100         C5             C7
D5        years < 1          C6             C7
D5        years > 60         C8             C7
"""

import unittest

from investment_assistant.calculators import project_growth


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_only_lump_sum_is_zero(self):
        """D3 true and false, so false. Expected: 1227.26."""
        result = project_growth(0, 100, 5, 1)
        self.assertAlmostEqual(1227.26, result["final_value"], places=2)

    def test_c2_only_contribution_is_zero(self):
        """D3 false and true, so false. Expected: 1050.00."""
        result = project_growth(1000, 0, 5, 1)
        self.assertAlmostEqual(1050.00, result["final_value"], places=2)

    def test_c3_both_amounts_are_zero(self):
        """D3 true and true, so true. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(0, 0, 5, 1)

    def test_c4_rate_too_low(self):
        """D4 true or false, so true. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, -100, 1)

    def test_c5_rate_too_high(self):
        """D4 false or true, so true. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 100.5, 1)

    def test_c6_too_few_years(self):
        """D5 true or false, so true. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 5, 0)

    def test_c7_every_condition_false(self):
        """D1 to D5 false. Expected: 2277.26."""
        result = project_growth(1000, 100, 5, 1)
        self.assertAlmostEqual(2277.26, result["final_value"], places=2)

    def test_c8_too_many_years(self):
        """D5 false or true, so true. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 100, 5, 61)

    def test_c9_negative_amounts(self):
        """D1 true, then D2 true. Expected: ValueError for both."""
        with self.assertRaises(ValueError):
            project_growth(-1, 100, 5, 1)
        with self.assertRaises(ValueError):
            project_growth(1000, -1, 5, 1)

    def test_c10_pay_at_start_true(self):
        """D6 true (C7 makes it false). Expected: 2282.26."""
        result = project_growth(1000, 100, 5, 1, True)
        self.assertAlmostEqual(2282.26, result["final_value"], places=2)

    def test_c11_growth_conditions(self):
        """growth > 0 and growth < 0, both true and false."""
        cases = [(5, "gain"), (-5, "loss"), (0, "no change")]
        for rate, expected in cases:
            with self.subTest(rate=rate):
                result = project_growth(1000, 100, rate, 1)
                self.assertEqual(expected, result["outcome"])


if __name__ == "__main__":
    unittest.main()
