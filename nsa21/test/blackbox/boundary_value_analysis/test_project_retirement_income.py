"""NED-07 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input                              Boundary  Below    At      Above
age, lowest                        18        17       18      19
age, with retirement at 67         67        66       67      68
retirement age, highest            75        74       75      76
retirement age, State Pension      67        66       67      68
target income                      0         -0.01    0       0.01
State Pension                      0         -0.01    0       0.01
savings                            0         -0.01    0       0.01
yearly growth, lowest              -100      -100.01  -100    -99.99
yearly growth, highest             100       99.99    100     100.01
savings needed to last until 90    230000    229999   230000  230001
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_limits(self, position, refused, accepted):
        """Try values for one input, with the others kept valid."""
        for value in refused + accepted:
            inputs = [30, 67, 1000, 10, 0, 20000, 12000]
            inputs[position] = value
            with self.subTest(position=position, value=value):
                if value in refused:
                    self.assertRaises(
                        ValueError, project_retirement_income, *inputs)
                else:
                    result = project_retirement_income(*inputs)
                    self.assertEqual(90 - inputs[1], len(result["incomes"]))

    def test_ages(self):
        """Expected: 18 to 66 accepted, and retirement up to 75."""
        self.assert_limits(0, [17, 67, 68], [18, 19, 66])
        self.assert_limits(1, [76], [74, 75])

    def test_amounts(self):
        """Expected: a target of 0 refused, the other amounts from 0."""
        self.assert_limits(2, [-0.01], [0, 0.01])
        self.assert_limits(5, [-0.01, 0], [0.01])
        self.assert_limits(6, [-0.01], [0, 0.01])

    def test_growth(self):
        """Expected: accepted above -100 and up to 100."""
        self.assert_limits(4, [-100.01, -100, 100.01], [-99.99, 99.99, 100])

    def test_state_pension_age(self):
        """Expected: only savings used at 66, State Pension from 67."""
        for retirement_age, income in [(66, 0), (67, 12000), (68, 12000)]:
            with self.subTest(retirement_age=retirement_age):
                result = project_retirement_income(
                    65, retirement_age, 0, 0.01, 0, 20000, 12000)
                self.assertAlmostEqual(
                    income, result["incomes"][0][1], delta=1)

    def test_savings_needed(self):
        """23 years of 10000. Expected: short by 1 at 89, then enough."""
        for savings, short_from, last_income, left in [
                (229999, 89, 21999, 0), (230000, None, 22000, 0),
                (230001, None, 22000, 1)]:
            with self.subTest(savings=savings):
                result = project_retirement_income(
                    66, 67, savings, 0, 0, 22000, 12000)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual((89, last_income), result["incomes"][-1])
                self.assertEqual(left, result["left"])


if __name__ == "__main__":
    unittest.main()
