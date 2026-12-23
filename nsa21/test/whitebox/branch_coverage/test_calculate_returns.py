"""NED-03 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                     True test        False test
B1  amount_invested <= 0     test_b1          test_two_years
B2  years out of range       test_b2          test_two_years
B3  inflation out of range   test_b3          test_two_years
B4  yearly values loop       test_two_years   loop exit, same test
B5  value < 0                test_b5          test_two_years
B6  previous > 0             test_two_years   test_b6_false
B7  real_annualised > 0      test_two_years   test_b6_false
B8  real_annualised < 0      test_b6_false    test_b8_false
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch in the control flow graph at least once."""

    def test_b1_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, calculate_returns, 0, [1100], 3)

    def test_b2_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, calculate_returns, 1000, [], 3)

    def test_b3_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, calculate_returns, 1000, [1100], -100)

    def test_b5_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, calculate_returns, 1000, [-1], 3)

    def test_two_years(self):
        """Expected: 10% a year, and 6.80% after inflation."""
        result = calculate_returns(1000, [1100, 1210], 3)
        self.assertEqual([10.0, 10.0], result["yearly_returns"])
        self.assertAlmostEqual(6.80, result["real_annualised_return"], 2)
        self.assertEqual("ahead of inflation", result["outcome"])

    def test_b6_false(self):
        """The second year starts at 0. Expected: -31.35%."""
        result = calculate_returns(1000, [0, 500], 3)
        self.assertAlmostEqual(-31.35, result["real_annualised_return"], 2)
        self.assertEqual("behind inflation", result["outcome"])

    def test_b8_false(self):
        """B7 and B8 false. Expected: level with inflation."""
        result = calculate_returns(1000, [1000], 0)
        self.assertEqual(0, result["total_return"])
        self.assertEqual("level with inflation", result["outcome"])


if __name__ == "__main__":
    unittest.main()
