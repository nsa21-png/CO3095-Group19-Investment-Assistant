"""RHEMA-03 assess_capacity: symbolic execution.

The path conditions and tree are in assess_capacity_tree.md.
Each test uses one concrete input that satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacitySymbolicPaths(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    # P1: type(annual_income) not in (int, float)
    def test_01_annual_income_is_text(self):
        self.check_error("Annual income must be a number", annual_income="100")

    # P2: not math.isfinite(annual_income)
    def test_02_annual_income_is_infinite(self):
        self.check_error(
            "Annual income must be a finite", annual_income=float("inf")
        )

    # P3: annual_income < 0
    def test_03_annual_income_is_negative(self):
        self.check_error("Annual income cannot be negative", annual_income=-1)

    # P4: type(monthly_expenses) not in (int, float)
    def test_04_monthly_expenses_is_text(self):
        self.check_error(
            "Monthly expenses must be a number", monthly_expenses="100"
        )

    # P5: not math.isfinite(monthly_expenses)
    def test_05_monthly_expenses_is_infinite(self):
        self.check_error(
            "Monthly expenses must be a finite", monthly_expenses=float("inf")
        )

    # P6: monthly_expenses < 0
    def test_06_monthly_expenses_is_negative(self):
        self.check_error(
            "Monthly expenses cannot be negative", monthly_expenses=-1
        )

    # P7: type(savings) not in (int, float)
    def test_07_savings_is_text(self):
        self.check_error("Savings must be a number", savings="100")

    # P8: not math.isfinite(savings)
    def test_08_savings_is_infinite(self):
        self.check_error("Savings must be a finite", savings=float("inf"))

    # P9: savings < 0
    def test_09_savings_is_negative(self):
        self.check_error("Savings cannot be negative", savings=-1)

    # P10: type(debt) not in (int, float)
    def test_10_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")

    # P11: not math.isfinite(debt)
    def test_11_debt_is_infinite(self):
        self.check_error("Debt must be a finite", debt=float("inf"))

    # P12: debt < 0
    def test_12_debt_is_negative(self):
        self.check_error("Debt cannot be negative", debt=-1)

    # P13: type(years) is not int
    def test_13_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # P14: years < 0
    def test_14_years_too_low(self):
        self.check_error("Years must be from 0 to 60", years=-1)

    # P15: years > 60
    def test_15_years_too_high(self):
        self.check_error("Years must be from 0 to 60", years=61)

    # P16: valid input and annual_income / 12 < monthly_expenses
    def test_16_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.7},
            monthly_expenses=3001,
            savings=20000,
        )

    # P17: valid input and monthly_expenses > 0 and savings / monthly_expenses
    # < 3 and annual_income / 12 >= monthly_expenses
    def test_17_little_saved(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 2.5}, savings=5000
        )

    # P18: valid input and years < 5 and savings / monthly_expenses >= 6 and
    # debt == 0
    def test_18_money_needed_soon(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=4
        )

    # P19: valid input and years < 10 and debt > savings and savings /
    # monthly_expenses < 6 and annual_income / 12 == monthly_expenses
    def test_19_too_few_points(self):
        self.check(
            {"level": "low", "points": 2, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=9001,
            years=5,
        )

    # P20: valid input and 3 <= savings / monthly_expenses < 6 and 0 < debt <=
    # savings and 5 <= years < 10
    def test_20_several_medium_factors(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 3.0},
            savings=6000,
            debt=6000,
            years=5,
        )

    # P21: valid input and debt > savings and savings / monthly_expenses >= 6
    # and years >= 10
    def test_21_large_debt(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0}, debt=12001
        )

    # P22: valid input and 0 < annual_income / 12 - monthly_expenses < 0.2 *
    # annual_income / 12 and debt == 0
    def test_22_small_spare_income(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            monthly_expenses=2500,
            savings=15000,
        )

    # P23: valid input and monthly_expenses == 0
    def test_23_no_expenses(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": float("inf")},
            monthly_expenses=0,
        )

    # P24: valid input and savings / monthly_expenses >= 6 and annual_income /
    # 12 - monthly_expenses >= 0.2 * annual_income / 12 and debt == 0 and
    # years >= 10
    def test_24_every_factor_strong(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})


if __name__ == "__main__":
    unittest.main()
