"""NED-04 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
compare_platform_costs at least once.

A platform is (name, percentage fee, flat fee, cost of a trade, fee cap).
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

FLAT = ("Flat", 0, 100, 0, 0)


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_balance_statement(self):
        """Runs the first raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Balance"):
            compare_platform_costs(0, 1, [FLAT, FLAT])

    def test_trades_statement(self):
        """Runs the second raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Trades"):
            compare_platform_costs(1000, -1, [FLAT, FLAT])

    def test_number_statement(self):
        """Runs the third raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Compare 2 to 10"):
            compare_platform_costs(1000, 1, [FLAT])

    def test_negative_fee_statement(self):
        """Runs the fourth raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            compare_platform_costs(1000, 1, [FLAT, ("Bad", 0, -1, 0, 0)])

    def test_percentage_statement(self):
        """Runs the fifth raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Percentage fee"):
            compare_platform_costs(1000, 1, [FLAT, ("Bad", 11, 0, 0, 0)])

    def test_capped_and_one_cheapest(self):
        """Expected: 100 capped at 40, so 60 cheaper than the flat fee."""
        result = compare_platform_costs(
            10000, 1, [FLAT, ("Capped", 1, 0, 0, 40)])
        self.assertEqual("Capped", result["cheapest"])
        self.assertEqual(60, result["saving"])
        self.assertEqual("one cheapest", result["outcome"])

    def test_same_cost(self):
        """Expected: no saving."""
        result = compare_platform_costs(1000, 1, [FLAT, FLAT])
        self.assertEqual(0, result["saving"])
        self.assertEqual("same cost", result["outcome"])

    def test_joint_cheapest(self):
        """Expected: two at 100, 50 cheaper than the third."""
        result = compare_platform_costs(
            1000, 1, [FLAT, FLAT, ("Dear", 0, 150, 0, 0)])
        self.assertEqual(50, result["saving"])
        self.assertEqual("joint cheapest", result["outcome"])


if __name__ == "__main__":
    unittest.main()
