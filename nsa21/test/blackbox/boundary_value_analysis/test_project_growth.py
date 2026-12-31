"""NED-01 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them. Low, middle and high values are also tested, as taught in Lecture 7.

Input                 Boundary  Below    At       Above
lump_sum              0         -0.01    0        0.01
monthly_contribution  0         -0.01    0        0.01
annual_rate           -100      -100.01  -100     -99.99
annual_rate           100       99.99    100      100.01
years                 1         0        1        2
years                 60        59       60       61
"""

import unittest

from investment_assistant.calculators import project_growth


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_final_value(self, expected, *inputs):
        """Check that the inputs give the expected final value."""
        actual = project_growth(*inputs)["final_value"]
        self.assertAlmostEqual(expected, actual, places=2)

    def assert_rejected(self, *inputs):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            project_growth(*inputs)

    def test_lump_sum_around_zero(self):
        """Expected: ValueError, 1227.26, 1227.27."""
        self.assert_rejected(-0.01, 100, 5, 1)
        self.assert_final_value(1227.26, 0, 100, 5, 1)
        self.assert_final_value(1227.27, 0.01, 100, 5, 1)

    def test_contribution_around_zero(self):
        """Expected: ValueError, 1050.00, 1050.12."""
        self.assert_rejected(1000, -0.01, 5, 1)
        self.assert_final_value(1050.00, 1000, 0, 5, 1)
        self.assert_final_value(1050.12, 1000, 0.01, 5, 1)

    def test_lowest_rate(self):
        """Expected: ValueError, ValueError, 0.10."""
        self.assert_rejected(1000, 0, -100.01, 1)
        self.assert_rejected(1000, 0, -100, 1)
        self.assert_final_value(0.10, 1000, 0, -99.99, 1)

    def test_highest_rate(self):
        """Expected: 1999.90, 2000.00, ValueError."""
        self.assert_final_value(1999.90, 1000, 0, 99.99, 1)
        self.assert_final_value(2000.00, 1000, 0, 100, 1)
        self.assert_rejected(1000, 0, 100.01, 1)

    def test_fewest_years(self):
        """Expected: ValueError, 1050.00, 1102.50."""
        self.assert_rejected(1000, 0, 5, 0)
        self.assert_final_value(1050.00, 1000, 0, 5, 1)
        self.assert_final_value(1102.50, 1000, 0, 5, 2)

    def test_most_years(self):
        """Expected: 17789.70, 18679.19, ValueError."""
        self.assert_final_value(17789.70, 1000, 0, 5, 59)
        self.assert_final_value(18679.19, 1000, 0, 5, 60)
        self.assert_rejected(1000, 0, 5, 61)

    def test_low_middle_and_high_years(self):
        """Expected: ValueError at -20, 4321.94 at 30, ValueError at 100."""
        self.assert_rejected(1000, 0, 5, -20)
        self.assert_final_value(4321.94, 1000, 0, 5, 30)
        self.assert_rejected(1000, 0, 5, 100)


if __name__ == "__main__":
    unittest.main()
