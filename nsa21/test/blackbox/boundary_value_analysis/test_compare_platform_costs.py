"""NED-04 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

A platform is (name, percentage fee, flat fee, cost of a trade, fee cap).

Input or output       Boundary  Below   At     Above
balance               0         -0.01   0      0.01
trades                0         -1      0      1
number of platforms   2         1       2      3
number of platforms   10        9       10     11
percentage fee        0         -0.01   0      0.01
percentage fee        10        9.99    10     10.01
flat fee              0         -0.01   0      0.01
cost of a trade       0         -0.01   0      0.01
fee cap               0         -0.01   0      0.01
fee against its cap   50        49.99   50     50.01
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

FLAT = ("Flat", 0, 5000, 0, 0)


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_rejected(self, *inputs):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            compare_platform_costs(*inputs)

    def assert_cost(self, expected, *platform):
        """Check the yearly cost of a platform for 10000 and 10 trades."""
        result = compare_platform_costs(
            10000, 10, [("Test",) + platform, FLAT])
        self.assertAlmostEqual(expected, dict(result["costs"])["Test"], 2)

    def test_balance_limit(self):
        """Expected: ValueError at 0 and below, accepted above."""
        self.assert_rejected(-0.01, 1, [FLAT, FLAT])
        self.assert_rejected(0, 1, [FLAT, FLAT])
        result = compare_platform_costs(0.01, 1, [FLAT, FLAT])
        self.assertEqual("same cost", result["outcome"])

    def test_trades_limit(self):
        """Expected: ValueError for -1, then costs of 0 and 5."""
        trading = ("Trading", 0, 0, 5, 0)
        self.assert_rejected(10000, -1, [trading, FLAT])
        for trades, expected in [(0, 0), (1, 5)]:
            with self.subTest(trades=trades):
                result = compare_platform_costs(
                    10000, trades, [trading, FLAT])
                self.assertEqual(("Trading", expected), result["costs"][0])

    def test_number_of_platforms(self):
        """Expected: ValueError for 1 and 11, accepted from 2 to 10."""
        for number in (1, 11):
            with self.subTest(number=number):
                self.assert_rejected(10000, 10, [FLAT] * number)
        for number in (2, 3, 9, 10):
            with self.subTest(number=number):
                result = compare_platform_costs(10000, 10, [FLAT] * number)
                self.assertEqual(number, len(result["costs"]))

    def test_percentage_fee_limits(self):
        """Expected: 0, 1, 999 and 1000, ValueError outside 0 to 10."""
        for fee, cost in [(0, 0), (0.01, 1), (9.99, 999), (10, 1000)]:
            with self.subTest(fee=fee):
                self.assert_cost(cost, fee, 0, 0, 0)
        for fee in (-0.01, 10.01):
            with self.subTest(fee=fee):
                self.assert_rejected(
                    10000, 10, [("Test", fee, 0, 0, 0), FLAT])

    def test_fixed_fee_limits(self):
        """Expected: ValueError below 0, then the costs listed."""
        self.assert_rejected(10000, 10, [("Test", 0, -0.01, 0, 0), FLAT])
        self.assert_rejected(10000, 10, [("Test", 0, 0, -0.01, 0), FLAT])
        self.assert_cost(0, 0, 0, 0, 0)
        self.assert_cost(0.01, 0, 0.01, 0, 0)
        self.assert_cost(0.10, 0, 0, 0.01, 0)

    def test_fee_cap_limit(self):
        """Expected: ValueError below 0, no cap at 0, capped above."""
        self.assert_rejected(10000, 10, [("Test", 1, 0, 0, -0.01), FLAT])
        self.assert_cost(100, 1, 0, 0, 0)
        self.assert_cost(0.01, 1, 0, 0, 0.01)

    def test_fee_reaches_its_cap(self):
        """Expected: 49.99, then 50 at the cap and above it."""
        for fee, cost in [(0.4999, 49.99), (0.5, 50), (0.5001, 50)]:
            with self.subTest(fee=fee):
                self.assert_cost(cost, fee, 0, 0, 50)


if __name__ == "__main__":
    unittest.main()
