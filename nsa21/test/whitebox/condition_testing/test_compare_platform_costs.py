"""NED-04 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the two combined decisions.

Condition                        True case   False case
balance <= 0                     C1          C8
trades < 0                       C2          C8
number of platforms < 2          C3          C8
number of platforms > 10         C4          C8
smallest fee < 0                 C5          C8
percent_fee > 10                 C6          C8
fee_cap > 0                      C7, C9      C8
holding_cost > fee_cap           C9          C7
saving == 0                      C10         C8
two lowest costs are equal       C11         C8
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

PLAIN = ("Plain", 1, 0, 0, 0)
FLAT = ("Flat", 0, 150, 0, 0)


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c6_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [
            ("C1", -1, 0, [PLAIN, FLAT]),
            ("C2", 10000, -1, [PLAIN, FLAT]),
            ("C3", 10000, 0, [PLAIN]),
            ("C4", 10000, 0, [PLAIN] * 11),
            ("C5", 10000, 0, [PLAIN, ("Bad", -1, 0, 0, 0)]),
            ("C6", 10000, 0, [PLAIN, ("Bad", 11, 0, 0, 0)]),
        ]
        for case, balance, trades, platforms in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    compare_platform_costs(balance, trades, platforms)

    def test_c7_to_c9_fee_cap(self):
        """The fee is 100. Expected: 100 with a cap of 120 or none, 80."""
        for case, cap, expected in [("C7", 120, 100), ("C8", 0, 100),
                                    ("C9", 80, 80)]:
            with self.subTest(case=case):
                result = compare_platform_costs(
                    10000, 0, [("Test", 1, 0, 0, cap), FLAT])
                self.assertEqual(("Test", expected), result["costs"][0])
                self.assertEqual("one cheapest", result["outcome"])

    def test_c10_and_c11_equal_costs(self):
        """Expected: same cost, then joint cheapest."""
        for case, platforms, expected in [
                ("C10", [PLAIN, PLAIN], "same cost"),
                ("C11", [PLAIN, PLAIN, FLAT], "joint cheapest")]:
            with self.subTest(case=case):
                result = compare_platform_costs(10000, 0, platforms)
                self.assertEqual(expected, result["outcome"])


if __name__ == "__main__":
    unittest.main()
