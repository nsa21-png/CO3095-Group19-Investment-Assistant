"""NED-04 black-box tests: equivalence partitioning.

Tool: unittest. Inputs and outputs are split into classes, and one value
stands for each class.

A platform is (name, percentage fee, flat fee, cost of a trade, fee cap).

Class  Input or output       Range              Value   Expected
EP1    balance               0 or less          -500    ValueError
EP2    balance               above 0 (valid)    20000   accepted
EP3    trades                below 0 (invalid)  -3      ValueError
EP4    trades                0 or more (valid)  12      accepted
EP5    number of platforms   below 2 (invalid)  1       ValueError
EP6    number of platforms   2 to 10 (valid)    3       accepted
EP7    number of platforms   above 10           15      ValueError
EP8    any platform fee      below 0 (invalid)  -2      ValueError
EP9    percentage fee        above 10           25      ValueError
EP10   fee cap               0, so no cap       0       full fee
EP11   fee cap               above the fee      200     full fee
EP12   fee cap               below the fee      45      the cap
EP13   outcome               lowest cost once   -       one cheapest
EP14   outcome               lowest cost twice  -       joint cheapest
EP15   outcome               all costs equal    -       same cost
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

ALPHA = ("Alpha", 0.25, 0, 5, 0)
BETA = ("Beta", 0.45, 0, 1.5, 45)
GAMMA = ("Gamma", 0, 120, 0, 0)


class TestEquivalencePartitioning(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_valid_classes(self):
        """EP2, EP4, EP6, EP10, EP12, EP13: expected Beta, saving 57.

        Alpha: 20000 x 0.25% + 12 x 5 = 110. Beta: 90 capped at 45, plus
        12 x 1.50 = 63. Gamma: 120 flat.
        """
        result = compare_platform_costs(20000, 12, [ALPHA, BETA, GAMMA])
        self.assertEqual([("Beta", 63), ("Alpha", 110), ("Gamma", 120)],
                         result["costs"])
        self.assertEqual("Beta", result["cheapest"])
        self.assertAlmostEqual(57, result["saving"], places=2)
        self.assertEqual("one cheapest", result["outcome"])

    def test_invalid_balance(self):
        """EP1: expected ValueError."""
        with self.assertRaises(ValueError):
            compare_platform_costs(-500, 12, [ALPHA, BETA])

    def test_invalid_trades(self):
        """EP3: expected ValueError."""
        with self.assertRaises(ValueError):
            compare_platform_costs(20000, -3, [ALPHA, BETA])

    def test_invalid_number_of_platforms(self):
        """EP5 and EP7: expected ValueError."""
        for platforms in ([ALPHA], [ALPHA] * 15):
            with self.subTest(number=len(platforms)):
                with self.assertRaises(ValueError):
                    compare_platform_costs(20000, 12, platforms)

    def test_invalid_fees(self):
        """EP8 and EP9: expected ValueError for each fee."""
        cases = [("Bad", -2, 0, 0, 0), ("Bad", 0, -2, 0, 0),
                 ("Bad", 0, 0, -2, 0), ("Bad", 0, 0, 0, -2),
                 ("Bad", 25, 0, 0, 0)]
        for platform in cases:
            with self.subTest(platform=platform):
                with self.assertRaises(ValueError):
                    compare_platform_costs(20000, 12, [ALPHA, platform])

    def test_cap_above_the_fee(self):
        """EP11: expected the full fee of 90."""
        result = compare_platform_costs(
            20000, 0, [("Capped", 0.45, 0, 0, 200), GAMMA])
        self.assertEqual(("Capped", 90), result["costs"][0])

    def test_outcome_classes(self):
        """EP14 and EP15: expected joint cheapest, then same cost."""
        cases = [([ALPHA, ALPHA, GAMMA], "joint cheapest"),
                 ([ALPHA, ALPHA], "same cost")]
        for platforms, expected in cases:
            with self.subTest(expected=expected):
                result = compare_platform_costs(20000, 12, platforms)
                self.assertEqual(expected, result["outcome"])


if __name__ == "__main__":
    unittest.main()
