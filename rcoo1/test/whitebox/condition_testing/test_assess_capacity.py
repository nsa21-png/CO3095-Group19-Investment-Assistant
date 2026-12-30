"""RHEMA-03 assess_capacity: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityConditions(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    def test_01_spare_below_zero_only(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=23000,
        )

    def test_02_months_below_three_only(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 2.0}, savings=4000
        )

    def test_03_years_below_five_only(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=3
        )

    def test_04_points_below_four_only(self):
        self.check(
            {"level": "low", "points": 2, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            debt=20000,
            years=5,
        )

    def test_05_all_four_false(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})

    def test_06_years_low_bound_true(self):
        self.check_error("Years must be from", years=-2)

    def test_07_years_high_bound_true(self):
        self.check_error("Years must be from", years=62)


if __name__ == "__main__":
    unittest.main()
