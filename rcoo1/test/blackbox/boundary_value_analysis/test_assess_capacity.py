"""RHEMA-03 assess_capacity: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityBoundaries(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    def test_01_income_below_zero(self):
        self.check_error("Annual income cannot", annual_income=-0.01)

    def test_02_income_zero(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=0,
        )

    def test_03_years_below_zero(self):
        self.check_error("Years", years=-1)

    def test_04_years_zero(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=0
        )

    def test_05_years_four(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=4
        )

    def test_06_years_five(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0}, years=5
        )

    def test_07_years_nine(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0}, years=9
        )

    def test_08_years_ten(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": 6.0}, years=10
        )

    def test_09_years_sixty(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": 6.0}, years=60
        )

    def test_10_years_sixty_one(self):
        self.check_error("Years", years=61)

    def test_11_just_under_three_months(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 3.0}, savings=5999
        )

    def test_12_exactly_three_months(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 3.0}, savings=6000
        )

    def test_13_just_under_six_months(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            savings=11999,
        )

    def test_14_exactly_six_months(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": 6.0},
            savings=12000,
        )

    def test_15_spare_just_under_a_fifth(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.2},
            monthly_expenses=2400.01,
            savings=15000,
        )

    def test_16_spare_exactly_a_fifth(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": 6.2},
            monthly_expenses=2400,
            savings=15000,
        )

    def test_17_spare_zero(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0},
            monthly_expenses=3000,
            savings=18000,
        )

    def test_18_debt_equal_to_savings(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0}, debt=12000
        )

    def test_19_debt_just_over_savings(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0},
            debt=12000.01,
        )

    def test_20_three_points(self):
        self.check(
            {"level": "low", "points": 3, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=9000,
            years=5,
        )

    def test_21_four_points(self):
        self.check(
            {"level": "medium", "points": 4, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            years=5,
        )


if __name__ == "__main__":
    unittest.main()
