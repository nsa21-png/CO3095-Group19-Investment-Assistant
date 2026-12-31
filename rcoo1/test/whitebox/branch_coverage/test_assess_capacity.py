"""RHEMA-03 assess_capacity: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityBranches(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    # Condition: type(annual_income) not in (int, float)
    def test_01_annual_income_is_text(self):
        self.check_error("Annual income must be a number", annual_income="100")

    # Condition: type(years) is not int
    def test_02_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Condition: annual_income / 12 < monthly_expenses
    def test_03_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.7},
            monthly_expenses=3001,
            savings=20000,
        )

    # Condition: monthly_expenses > 0 and savings / monthly_expenses < 3 and
    # annual_income / 12 >= monthly_expenses
    def test_04_little_saved(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 2.5}, savings=5000
        )

    # Condition: years < 5 and savings / monthly_expenses >= 6 and debt == 0
    def test_05_money_needed_soon(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=4
        )

    # Condition: years < 10 and debt > savings and savings / monthly_expenses
    # < 6 and annual_income / 12 == monthly_expenses
    def test_06_too_few_points(self):
        self.check(
            {"level": "low", "points": 2, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=9001,
            years=5,
        )

    # Condition: 3 <= savings / monthly_expenses < 6 and 0 < debt <= savings
    # and 5 <= years < 10
    def test_07_several_medium_factors(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 3.0},
            savings=6000,
            debt=6000,
            years=5,
        )

    # Condition: 0 < annual_income / 12 - monthly_expenses < 0.2 *
    # annual_income / 12 and debt == 0
    def test_08_small_spare_income(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            monthly_expenses=2500,
            savings=15000,
        )


if __name__ == "__main__":
    unittest.main()
