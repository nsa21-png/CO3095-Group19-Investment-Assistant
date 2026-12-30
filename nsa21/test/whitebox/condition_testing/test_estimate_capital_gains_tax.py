"""NED-05 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the two combined decisions.

Condition                  True case   False case
number of sales < 1        C1          C6
number of sales > 20       C2          C6
taxable_income < 0         C3          C6
received < 0               C4          C6
paid < 0                   C5          C6
received > paid            C6          C7
net_gain <= 0              C7          C6
taxable_gain == 0          C8          C6
higher_part == 0           C6          C9
basic_part == 0            C9          C10
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

SALE = (5000, 1000)


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c5_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [
            ("C1", [], 0),
            ("C2", [SALE] * 21, 0),
            ("C3", [SALE], -1),
            ("C4", [(-1, 1000)], 0),
            ("C5", [(5000, -1)], 0),
        ]
        for case, sales, income in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    estimate_capital_gains_tax(sales, income)

    def test_c6_to_c10_accepted(self):
        """Expected: the outcome and tax listed for each case.

        SALE leaves 1000 to tax: 180 at 18%, 240 at 24%, or 500 at each
        rate, which is 90 + 120 = 210.
        """
        cases = [
            ("C6", SALE, 0, "basic rate", 180),
            ("C7", (1000, 1000), 0, "no gain", 0),
            ("C8", (4000, 1000), 0, "within allowance", 0),
            ("C9", SALE, 40000, "higher rate", 240),
            ("C10", SALE, 37200, "both rates", 210),
        ]
        for case, sale, income, outcome, tax in cases:
            with self.subTest(case=case):
                result = estimate_capital_gains_tax([sale], income)
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
