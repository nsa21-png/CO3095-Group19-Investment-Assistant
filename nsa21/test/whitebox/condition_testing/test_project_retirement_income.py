"""NED-07 white-box tests: condition testing.

Tool: unittest. Every single condition is made both true and false,
including each half of the combined decisions.

Condition                  True case   False case
age < 18                   C1          C6
age >= retirement_age      C2          C6
retirement_age > 75        C3          C6
target_income <= 0         C4          C6
state_pension < 0          C5          C6
year_age >= 67             C6          C7
left < drawn               C8          C6
short_from is None         C8          C8, the year after
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestConditions(unittest.TestCase):
    """Makes each condition true and false at least once."""

    def test_c1_to_c5_refused(self):
        """One condition true in each case. Expected: ValueError."""
        cases = [("C1", (17, 67, 1000, 0, 0, 500, 0)),
                 ("C2", (70, 67, 1000, 0, 0, 500, 0)),
                 ("C3", (40, 76, 1000, 0, 0, 500, 0)),
                 ("C4", (40, 67, 1000, 0, 0, 0, 0)),
                 ("C5", (40, 67, 1000, 0, 0, 500, -1))]
        for case, inputs in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    project_retirement_income(*inputs)

    def test_c6_to_c8_accepted(self):
        """The target is 500 and the State Pension is 400.

        Expected: C6 uses 100 for 23 years, so 200 is left. C7 uses 500
        at 66 as well. C8 uses 100 for 5 years, then the savings are gone.
        """
        cases = [("C6", 67, 2500, None, 200), ("C7", 66, 2900, None, 100),
                 ("C8", 67, 550, 72, 0)]
        for case, retirement_age, savings, short_from, left in cases:
            with self.subTest(case=case):
                result = project_retirement_income(
                    40, retirement_age, savings, 0, 0, 500, 400)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual(left, result["left"])


if __name__ == "__main__":
    unittest.main()
