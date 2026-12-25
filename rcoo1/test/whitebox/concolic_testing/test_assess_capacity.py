"""RHEMA-03 assess_capacity: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint on an earlier path.
See assess_capacity_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityConcolic(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    # Seed run
    def test_01_every_factor_strong(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})

    # Aim for P23: monthly_expenses == 0
    def test_02_no_expenses(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": float("inf")},
            monthly_expenses=0,
        )

    # Aim for P22: 0 < annual_income / 12 - monthly_expenses < 0.2 *
    # annual_income / 12 and debt == 0
    def test_03_small_spare_income(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            monthly_expenses=2500,
            savings=15000,
        )

    # Aim for P21: debt > savings and savings / monthly_expenses >= 6 and
    # years >= 10
    def test_04_large_debt(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0}, debt=12001
        )

    # Aim for P20: 3 <= savings / monthly_expenses < 6 and 0 < debt <= savings
    # and 5 <= years < 10
    def test_05_several_medium_factors(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 3.0},
            savings=6000,
            debt=6000,
            years=5,
        )

    # Aim for P19: years < 10 and debt > savings and savings /
    # monthly_expenses < 6 and annual_income / 12 == monthly_expenses
    def test_06_too_few_points(self):
        self.check(
            {"level": "low", "points": 2, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=9001,
            years=5,
        )

    # Aim for P18: years < 5 and savings / monthly_expenses >= 6 and debt == 0
    def test_07_money_needed_soon(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=4
        )

    # Aim for P17: monthly_expenses > 0 and savings / monthly_expenses < 3 and
    # annual_income / 12 >= monthly_expenses
    def test_08_little_saved(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 2.5}, savings=5000
        )

    # Aim for P16: annual_income / 12 < monthly_expenses
    def test_09_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.7},
            monthly_expenses=3001,
            savings=20000,
        )

    # Aim for P15: years > 60
    def test_10_years_too_high(self):
        self.check_error("Years must be from 0 to 60", years=61)

    # Aim for P14: years < 0
    def test_11_years_too_low(self):
        self.check_error("Years must be from 0 to 60", years=-1)

    # Aim for P13: type(years) is not int
    def test_12_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Aim for P12: debt < 0
    def test_13_debt_is_negative(self):
        self.check_error("Debt cannot be negative", debt=-1)

    # Aim for P11: not math.isfinite(debt)
    def test_14_debt_is_infinite(self):
        self.check_error("Debt must be a finite", debt=float("inf"))

    # Aim for P10: type(debt) not in (int, float)
    def test_15_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")

    # Aim for P9: savings < 0
    def test_16_savings_is_negative(self):
        self.check_error("Savings cannot be negative", savings=-1)

    # Aim for P8: not math.isfinite(savings)
    def test_17_savings_is_infinite(self):
        self.check_error("Savings must be a finite", savings=float("inf"))

    # Aim for P7: type(savings) not in (int, float)
    def test_18_savings_is_text(self):
        self.check_error("Savings must be a number", savings="100")

    # Aim for P6: monthly_expenses < 0
    def test_19_monthly_expenses_is_negative(self):
        self.check_error(
            "Monthly expenses cannot be negative", monthly_expenses=-1
        )

    # Aim for P5: not math.isfinite(monthly_expenses)
    def test_20_monthly_expenses_is_infinite(self):
        self.check_error(
            "Monthly expenses must be a finite", monthly_expenses=float("inf")
        )

    # Aim for P4: type(monthly_expenses) not in (int, float)
    def test_21_monthly_expenses_is_text(self):
        self.check_error(
            "Monthly expenses must be a number", monthly_expenses="100"
        )

    # Aim for P3: annual_income < 0
    def test_22_annual_income_is_negative(self):
        self.check_error("Annual income cannot be negative", annual_income=-1)

    # Aim for P2: not math.isfinite(annual_income)
    def test_23_annual_income_is_infinite(self):
        self.check_error(
            "Annual income must be a finite", annual_income=float("inf")
        )

    # Aim for P1: type(annual_income) not in (int, float)
    def test_24_annual_income_is_text(self):
        self.check_error("Annual income must be a number", annual_income="100")


if __name__ == "__main__":
    unittest.main()
