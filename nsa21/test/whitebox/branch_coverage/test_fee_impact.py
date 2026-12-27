"""NED-02 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                     True test          False test
B1  annual_fee out of range  test_b1            test_two_years
B2  other_fee out of range   test_b2            test_two_years
B3  years loop               test_two_years     loop exit, same test
B4  value without fees > 0   test_two_years     test_b4_false
B5  cost_percent == 0        test_b4_false      test_two_years
B6  cost_percent < 5         test_two_years     test_b7_true
B7  cost_percent < 15        test_b7_true       test_b7_false
B8  annual_fee < other_fee   test_b7_true       test_two_years
B9  annual_fee > other_fee   test_two_years     test_b7_false
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch in the control flow graph at least once."""

    def test_b1_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, fee_impact, 1000, 0, 5, 1, 11, 1)

    def test_b2_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, fee_impact, 1000, 0, 5, 1, 1, -1)

    def test_two_years(self):
        """Expected: costs of 24.29 and 69.52, and the other is cheaper."""
        result = fee_impact(1000, 100, 5, 2, 1.5, 0.5)
        self.assertEqual([24.29, 69.52], result["yearly_costs"])
        self.assertEqual("low", result["impact"])
        self.assertEqual("other", result["cheaper_option"])

    def test_b4_false(self):
        """The value without fees rounds to 0. Expected: no impact."""
        result = fee_impact(1, 0, -99.99, 60, 1, 0)
        self.assertEqual(0, result["value_without_fees"])
        self.assertEqual("none", result["impact"])

    def test_b7_true(self):
        """Expected: medium impact, and the current option is cheaper."""
        result = fee_impact(1000, 0, 5, 10, 1, 2)
        self.assertEqual("medium", result["impact"])
        self.assertEqual("current", result["cheaper_option"])

    def test_b7_false(self):
        """Expected: high impact, and both fees are the same."""
        result = fee_impact(1000, 0, 5, 20, 1, 1)
        self.assertEqual("high", result["impact"])
        self.assertEqual("same", result["cheaper_option"])
        self.assertEqual(0, result["saving"])


if __name__ == "__main__":
    unittest.main()
