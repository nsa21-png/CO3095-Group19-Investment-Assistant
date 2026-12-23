"""NED-02 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the two combined decisions.

Condition                True case  False case
annual_fee < 0           C1         C5
annual_fee > 10          C2         C5
other_fee < 0            C3         C5
other_fee > 10           C4         C5
value without fees > 0   C5         C6
cost_percent == 0        C6         C5
cost_percent < 5         C5         C7
cost_percent < 15        C7         C8
annual_fee < other_fee   C7         C5
annual_fee > other_fee   C5         C8
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c4_fees_out_of_range(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [("C1", -1, 1), ("C2", 11, 1), ("C3", 1, -1), ("C4", 1, 11)]
        for case, annual_fee, other_fee in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    fee_impact(1000, 0, 5, 1, annual_fee, other_fee)

    def test_c5_low_impact(self):
        """Expected: 1039.50 with the fee, low, other is cheaper."""
        result = fee_impact(1000, 0, 5, 1, 1, 0)
        self.assertAlmostEqual(1039.50, result["value_with_fee"], places=2)
        self.assertEqual("low", result["impact"])
        self.assertEqual("other", result["cheaper_option"])

    def test_c6_nothing_left(self):
        """Expected: a cost of 0% and no impact."""
        result = fee_impact(1, 0, -99.99, 60, 1, 0)
        self.assertEqual(0, result["cost_percent"])
        self.assertEqual("none", result["impact"])

    def test_c7_medium_impact(self):
        """Expected: 9.56%, medium, current is cheaper."""
        result = fee_impact(1000, 0, 5, 10, 1, 2)
        self.assertAlmostEqual(9.56, result["cost_percent"], places=2)
        self.assertEqual("medium", result["impact"])
        self.assertEqual("current", result["cheaper_option"])

    def test_c8_high_impact(self):
        """Expected: 18.21%, high, both fees are the same."""
        result = fee_impact(1000, 0, 5, 20, 1, 1)
        self.assertAlmostEqual(18.21, result["cost_percent"], places=2)
        self.assertEqual("high", result["impact"])
        self.assertEqual("same", result["cheaper_option"])


if __name__ == "__main__":
    unittest.main()
