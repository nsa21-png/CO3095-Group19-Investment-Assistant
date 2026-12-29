"""NED-06 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the combined decision.

Condition                       True case   False case
number of dividends < 1         C1          C5
number of dividends > 50        C2          C5
other_income < 0                C3          C5
payment < 0                     C4          C5
income > 125140                 C6          C5
income > 100000                 C7          C5
other_income < allowance        C8          C5
part > 0                        C5          C8
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c4_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [("C1", [], 0), ("C2", [100] * 51, 0),
                 ("C3", [100], -1), ("C4", [-1], 0)]
        for case, dividends, income in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    estimate_dividend_tax(dividends, income)

    def test_c5_to_c8_accepted(self):
        """2500 of dividends leaves 2000 to tax in C5 to C7.

        Expected: 10.75%, 39.35% and 35.75% of it, and no tax in C8.
        """
        cases = [("C5", 20000, 12570, 215), ("C6", 130000, 0, 787),
                 ("C7", 108000, 7320, 715), ("C8", 5000, 12570, 0)]
        for case, income, allowance, tax in cases:
            with self.subTest(case=case):
                result = estimate_dividend_tax([2500], income)
                self.assertEqual(allowance, result["personal_allowance"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
