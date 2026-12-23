"""NED-03 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input or output         Boundary  Below    At       Above
amount_invested         0         -0.01    0        0.01
number of values        1         0        1        2
number of values        60        59       60       61
each yearly value       0         -0.01    0        0.01
inflation_rate          -100      -100.01  -100     -99.99
inflation_rate          100       99.99    100      100.01
real_annualised_return  0         -0.01    0        0.01
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_rejected(self, *inputs):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_returns(*inputs)

    def test_amount_around_zero(self):
        """Expected: ValueError, ValueError, a 100% return."""
        self.assert_rejected(-0.01, [0.02], 0)
        self.assert_rejected(0, [0.02], 0)
        result = calculate_returns(0.01, [0.02], 0)
        self.assertAlmostEqual(100, result["total_return"], places=2)

    def test_number_of_values(self):
        """Expected: annualised returns below, ValueError for 0 and 61."""
        self.assert_rejected(1000, [], 3)
        self.assert_rejected(1000, [1050] * 61, 3)
        cases = [(1, 5.00), (2, 2.47), (59, 0.08), (60, 0.08)]
        for years, expected in cases:
            with self.subTest(years=years):
                result = calculate_returns(1000, [1050] * years, 3)
                self.assertAlmostEqual(
                    expected, result["annualised_return"], places=2)

    def test_yearly_value_around_zero(self):
        """Expected: ValueError, -100%, -99%."""
        self.assert_rejected(1, [-0.01], 3)
        for value, expected in [(0, -100), (0.01, -99)]:
            with self.subTest(value=value):
                result = calculate_returns(1, [value], 3)
                self.assertAlmostEqual(
                    expected, result["total_return"], places=2)

    def test_lowest_inflation(self):
        """Expected: ValueError, ValueError, 1049900%."""
        self.assert_rejected(1000, [1050], -100.01)
        self.assert_rejected(1000, [1050], -100)
        result = calculate_returns(1000, [1050], -99.99)
        self.assertAlmostEqual(
            1049900, result["real_annualised_return"], places=2)

    def test_highest_inflation(self):
        """Expected: -47.50%, -47.50%, ValueError."""
        for inflation in (99.99, 100):
            with self.subTest(inflation=inflation):
                result = calculate_returns(1000, [1050], inflation)
                self.assertAlmostEqual(
                    -47.50, result["real_annualised_return"], places=2)
        self.assert_rejected(1000, [1050], 100.01)

    def test_outcome_around_zero(self):
        """Expected: behind, level with and ahead of 5% inflation."""
        cases = [(1049.9, "behind inflation"), (1050, "level with inflation"),
                 (1050.1, "ahead of inflation")]
        for value, expected in cases:
            with self.subTest(value=value):
                result = calculate_returns(1000, [value], 5)
                self.assertEqual(expected, result["outcome"])


if __name__ == "__main__":
    unittest.main()
