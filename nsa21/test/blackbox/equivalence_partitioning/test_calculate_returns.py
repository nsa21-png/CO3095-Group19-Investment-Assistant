"""NED-03 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

Class  Input or output    Range              Value     Expected
EP1    amount_invested    0 or less          -50       ValueError
EP2    amount_invested    above 0 (valid)    1000      accepted
EP3    number of values   none               0         ValueError
EP4    number of values   1 to 60 (valid)    3         accepted
EP5    number of values   above 60           75        ValueError
EP6    each yearly value  below 0            -5        ValueError
EP7    each yearly value  0 or more (valid)  1100      accepted
EP8    inflation_rate     -100 or lower      -150      ValueError
EP9    inflation_rate     above -100 to 100  3         accepted
EP10   inflation_rate     above 100          150       ValueError
EP11   outcome            real return > 0    1331      ahead
EP12   outcome            real return < 0    900       behind
EP13   outcome            real return is 0   1030      level
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_valid_classes(self):
        """EP2, EP4, EP7, EP9, EP11: expected 33.1% in total."""
        result = calculate_returns(1000, [1100, 1050, 1331], 3)
        self.assertAlmostEqual(33.10, result["total_return"], places=2)
        self.assertAlmostEqual(10.00, result["annualised_return"], places=2)
        self.assertAlmostEqual(6.80, result["real_annualised_return"], 2)
        self.assertAlmostEqual(21.81, result["real_total_return"], places=2)
        self.assertEqual([10.0, -4.55, 26.76], result["yearly_returns"])
        self.assertEqual("ahead of inflation", result["outcome"])

    def test_invalid_classes(self):
        """EP1, EP3, EP5, EP6, EP8, EP10: expected ValueError."""
        cases = [
            ("EP1", (-50, [1100], 3)),
            ("EP3", (1000, [], 3)),
            ("EP5", (1000, [1100] * 75, 3)),
            ("EP6", (1000, [1100, -5, 1200], 3)),
            ("EP8", (1000, [1100], -150)),
            ("EP10", (1000, [1100], 150)),
        ]
        for case, inputs in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    calculate_returns(*inputs)

    def test_behind_inflation(self):
        """EP12: expected -12.62% after inflation."""
        result = calculate_returns(1000, [900], 3)
        self.assertAlmostEqual(-12.62, result["real_annualised_return"], 2)
        self.assertEqual("behind inflation", result["outcome"])

    def test_level_with_inflation(self):
        """EP13: expected 0% after inflation."""
        result = calculate_returns(1000, [1030], 3)
        self.assertAlmostEqual(0, result["real_annualised_return"], places=2)
        self.assertEqual("level with inflation", result["outcome"])


if __name__ == "__main__":
    unittest.main()
