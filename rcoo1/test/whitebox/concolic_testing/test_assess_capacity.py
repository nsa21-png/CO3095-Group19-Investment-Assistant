"""RHEMA-03 assess_capacity: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See assess_capacity_trace.md.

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

    # Seed run, path P17
    def test_01_every_factor_strong(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})

    # Run 1 with D8 made false: path P18
    def test_02_money_needed_soon(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=4
        )

    # Run 1 with D6 made false: path P19
    def test_03_large_debt(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0}, debt=12001
        )

    # Run 1 with D5 made false: path P20
    def test_04_small_spare_income(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            monthly_expenses=2500,
            savings=15000,
        )

    # Run 1 with D4 made false: path P21
    def test_05_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.7},
            monthly_expenses=3001,
            savings=20000,
        )

    # Run 1 with D2 made false: path P22
    def test_06_several_medium_factors(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 3.0},
            savings=6000,
            debt=6000,
            years=5,
        )

    # Run 6 with D4 made false: path P23
    def test_07_too_few_points(self):
        self.check(
            {"level": "low", "points": 2, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=9001,
            years=5,
        )

    # Run 6 with D3 made false: path P24
    def test_08_little_saved(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 2.5}, savings=5000
        )

    # Run 1 with D1 made true: path P16
    def test_09_no_expenses(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": float("inf")},
            monthly_expenses=0,
        )

    # Run 1 with C15 made true: path P15
    def test_10_years_too_high(self):
        self.check_error("Years must be from 0 to 60", years=61)

    # Run 1 with C14 made true: path P14
    def test_11_years_too_low(self):
        self.check_error("Years must be from 0 to 60", years=-1)

    # Run 1 with C13 made true: path P13
    def test_12_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Run 1 with C12 made true: path P12
    def test_13_debt_is_negative(self):
        self.check_error("Debt cannot be negative", debt=-1)

    # Run 1 with C11 made true: path P11
    def test_14_debt_is_infinite(self):
        self.check_error("Debt must be a finite", debt=float("inf"))

    # Run 1 with C10 made true: path P10
    def test_15_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")

    # Run 1 with C9 made true: path P9
    def test_16_savings_is_negative(self):
        self.check_error("Savings cannot be negative", savings=-1)

    # Run 1 with C8 made true: path P8
    def test_17_savings_is_infinite(self):
        self.check_error("Savings must be a finite", savings=float("inf"))

    # Run 1 with C7 made true: path P7
    def test_18_savings_is_text(self):
        self.check_error("Savings must be a number", savings="100")

    # Run 1 with C6 made true: path P6
    def test_19_monthly_expenses_is_negative(self):
        self.check_error(
            "Monthly expenses cannot be negative", monthly_expenses=-1
        )

    # Run 1 with C5 made true: path P5
    def test_20_monthly_expenses_is_infinite(self):
        self.check_error(
            "Monthly expenses must be a finite", monthly_expenses=float("inf")
        )

    # Run 1 with C4 made true: path P4
    def test_21_monthly_expenses_is_text(self):
        self.check_error(
            "Monthly expenses must be a number", monthly_expenses="100"
        )

    # Run 1 with C3 made true: path P3
    def test_22_annual_income_is_negative(self):
        self.check_error("Annual income cannot be negative", annual_income=-1)

    # Run 1 with C2 made true: path P2
    def test_23_annual_income_is_infinite(self):
        self.check_error(
            "Annual income must be a finite", annual_income=float("inf")
        )

    # Run 1 with C1 made true: path P1
    def test_24_annual_income_is_text(self):
        self.check_error("Annual income must be a number", annual_income="100")


if __name__ == "__main__":
    unittest.main()
