"""NED-02 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output       Range              Value   Expected
EP1    annual_fee            below 0 (invalid)  -2      ValueError
EP2    annual_fee            0 to 10 (valid)    1.5     accepted
EP3    annual_fee            above 10           25      ValueError
EP4    other_fee             below 0 (invalid)  -2      ValueError
EP5    other_fee             0 to 10 (valid)    0.5     accepted
EP6    other_fee             above 10           25      ValueError
EP7    the growth inputs     outside NED-01     -1000   ValueError
EP8    impact                0%                 0 fee   none
EP9    impact                above 0, below 5%  1 year  low
EP10   impact                5% to below 15%    10 yrs  medium
EP11   impact                15% or more        20 yrs  high
EP12   cheaper_option        current is lower   1, 2    current
EP13   cheaper_option        other is lower     1, 0.5  other
EP14   cheaper_option        fees are equal     1, 1    same
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_valid_classes(self):
        """EP2, EP5, EP10, EP13: expected a 1416.94 cost."""
        result = fee_impact(1000, 100, 5, 10, 1.5, 0.5)
        self.assertAlmostEqual(17065.21, result["value_without_fees"], 2)
        self.assertAlmostEqual(15648.27, result["value_with_fee"], 2)
        self.assertAlmostEqual(16577.67, result["value_with_other_fee"], 2)
        self.assertAlmostEqual(1416.94, result["fee_cost"], 2)
        self.assertAlmostEqual(8.30, result["cost_percent"], 2)
        self.assertAlmostEqual(929.40, result["saving"], 2)
        self.assertEqual("medium", result["impact"])
        self.assertEqual("other", result["cheaper_option"])

    def test_invalid_annual_fee(self):
        """EP1 and EP3: expected ValueError."""
        for fee in (-2, 25):
            with self.subTest(fee=fee):
                with self.assertRaises(ValueError):
                    fee_impact(1000, 100, 5, 10, fee, 0.5)

    def test_invalid_other_fee(self):
        """EP4 and EP6: expected ValueError."""
        for fee in (-2, 25):
            with self.subTest(fee=fee):
                with self.assertRaises(ValueError):
                    fee_impact(1000, 100, 5, 10, 1.5, fee)

    def test_invalid_growth_input(self):
        """EP7: expected ValueError."""
        with self.assertRaises(ValueError):
            fee_impact(-1000, 100, 5, 10, 1.5, 0.5)

    def test_impact_classes(self):
        """EP8 to EP11: expected none, low, medium, high."""
        cases = [(1, 0, "none"), (1, 1, "low"), (10, 1, "medium"),
                 (20, 1, "high")]
        for years, fee, expected in cases:
            with self.subTest(expected=expected):
                result = fee_impact(1000, 0, 5, years, fee, 0)
                self.assertEqual(expected, result["impact"])

    def test_cheaper_option_classes(self):
        """EP12 to EP14: expected current, other, same."""
        cases = [(2, "current"), (0.5, "other"), (1, "same")]
        for other_fee, expected in cases:
            with self.subTest(expected=expected):
                result = fee_impact(1000, 0, 5, 10, 1, other_fee)
                self.assertEqual(expected, result["cheaper_option"])


if __name__ == "__main__":
    unittest.main()
