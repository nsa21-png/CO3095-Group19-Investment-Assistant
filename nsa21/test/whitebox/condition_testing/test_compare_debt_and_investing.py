"""NED-08 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each part of the combined decisions.

Condition                  True case   False case
debt <= 0                  C1          C10
spare <= 0                 C2          C10
payment < 0                C3          C10
debt_rate < 0              C4          C10
debt_rate > 100            C5          C10
growth_rate <= -100        C6          C10
growth_rate > 100          C7          C10
years < 1                  C8          C10
years > 60                 C9          C10
owed == 0                  C10         C10, before month 5
cleared_month is None      C10         C10, after month 5
difference >= 1            C11         C10
difference <= -1           C12         C10
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c9_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [("C1", (0, 5, 50, 50, 5, 1)), ("C2", (500, 5, 50, 0, 5, 1)),
                 ("C3", (500, 5, -1, 50, 5, 1)),
                 ("C4", (500, -1, 50, 50, 5, 1)),
                 ("C5", (500, 101, 50, 50, 5, 1)),
                 ("C6", (500, 5, 50, 50, -100, 1)),
                 ("C7", (500, 5, 50, 50, 101, 1)),
                 ("C8", (500, 5, 50, 50, 5, 0)),
                 ("C9", (500, 5, 50, 50, 5, 61))]
        for case, inputs in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    compare_debt_and_investing(*inputs)

    def test_c10_to_c12_accepted(self):
        """500 at 100 a month is cleared in month 5 without interest.

        Expected: the advice in each case.
        """
        cases = [("C10", 0, 0, 5, "no difference"),
                 ("C11", 50, 0, 6, "pay off debt"),
                 ("C12", 0, 50, 5, "invest")]
        for case, debt_rate, growth, month, advice in cases:
            with self.subTest(case=case):
                result = compare_debt_and_investing(
                    500, debt_rate, 50, 50, growth, 1)
                self.assertEqual(month, result["debt_first_cleared"])
                self.assertEqual(advice, result["advice"])


if __name__ == "__main__":
    unittest.main()
