"""NED-09 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the combined decisions.

Condition              True case   False case
amount <= 0            C1          C12
months < 2             C2          C12
months > 60            C3          C12
annual_rate <= -100    C4          C12
annual_rate > 100      C5          C12
cash_rate < 0          C6          C12
cash_rate > 100        C7          C12
fall < 0               C8          C12
fall > 90              C9          C12
fall_month < 1         C10         C12
fall_month > months    C11         C12
fall > 0               C12         C13
month == fall_month    C12         C12, the other months
difference > 0         C13         C12
difference < 0         C12         C14
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c11_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [("C1", (0, 4, 5, 3, 10, 1)), ("C2", (4000, 1, 5, 3, 10, 1)),
                 ("C3", (4000, 61, 5, 3, 10, 1)),
                 ("C4", (4000, 4, -100, 3, 10, 1)),
                 ("C5", (4000, 4, 101, 3, 10, 1)),
                 ("C6", (4000, 4, 5, -1, 10, 1)),
                 ("C7", (4000, 4, 5, 101, 10, 1)),
                 ("C8", (4000, 4, 5, 3, -1, 1)),
                 ("C9", (4000, 4, 5, 3, 91, 1)),
                 ("C10", (4000, 4, 5, 3, 10, 0)),
                 ("C11", (4000, 4, 5, 3, 10, 5))]
        for case, inputs in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    compare_lump_sum_and_drip_feed(*inputs)

    def test_c12_to_c14_accepted(self):
        """4 payments of 1000. Expected: the option ahead in each case."""
        cases = [("C12", 0, 10, "drip-feeding"), ("C13", 10, 0, "lump sum"),
                 ("C14", 0, 0, "same")]
        for case, growth, fall, ahead in cases:
            with self.subTest(case=case):
                result = compare_lump_sum_and_drip_feed(
                    4000, 4, growth, 0, fall, 1)
                self.assertEqual(ahead, result["ahead"])


if __name__ == "__main__":
    unittest.main()
