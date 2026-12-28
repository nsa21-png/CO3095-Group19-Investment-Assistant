"""NED-01 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                   True test          False test
B1  lump_sum < 0           test_b1            test_two_years
B2  contribution < 0       test_b2            test_two_years
B3  both amounts are 0     test_b3            test_two_years
B4  rate out of range      test_b4            test_two_years
B5  years out of range     test_b5            test_two_years
B6  years loop             test_two_years     loop exit, same test
B7  months loop            test_two_years     loop exit, same test
B8  pay_at_start           test_b8            test_two_years
B9  growth > 0             test_two_years     test_b10
B10 growth < 0             test_b10           test_b10_false
"""

import unittest

from investment_assistant.calculators import project_growth


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch in the control flow graph at least once."""

    def test_b1_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, project_growth, -1, 0, 5, 1)

    def test_b2_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, project_growth, 0, -1, 5, 1)

    def test_b3_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, project_growth, 0, 0, 5, 1)

    def test_b4_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, project_growth, 1000, 0, -100, 1)

    def test_b5_true(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, project_growth, 1000, 0, 5, 61)

    def test_two_years(self):
        """B1 to B5 and B8 false, B6, B7 and B9 true. Expected: 3618.38."""
        result = project_growth(1000, 100, 5, 2)
        self.assertEqual([2277.26, 3618.38], result["yearly_balances"])
        self.assertEqual("gain", result["outcome"])

    def test_b8_true(self):
        """Expected: 2282.26."""
        result = project_growth(1000, 100, 5, 1, True)
        self.assertAlmostEqual(2282.26, result["final_value"], places=2)

    def test_b10_true(self):
        """B9 false, B10 true. Expected: a loss of 77.75."""
        result = project_growth(1000, 100, -5, 1)
        self.assertAlmostEqual(-77.75, result["growth"], places=2)
        self.assertEqual("loss", result["outcome"])

    def test_b10_false(self):
        """B9 and B10 false. Expected: no change."""
        result = project_growth(1000, 100, 0, 1)
        self.assertEqual("no change", result["outcome"])


if __name__ == "__main__":
    unittest.main()
