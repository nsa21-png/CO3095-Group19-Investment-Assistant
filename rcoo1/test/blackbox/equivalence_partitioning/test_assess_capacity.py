"""RHEMA-03 assess_capacity: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityPartitions(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    def test_01_seed_input(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})

    def test_02_valid_high_capacity(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": 15.0},
            savings=30000,
            years=25,
        )

    def test_03_valid_medium_capacity(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 4.0},
            savings=8000,
            debt=3000,
            years=7,
        )

    def test_04_valid_low_capacity_by_spending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=12000,
        )

    def test_05_valid_low_capacity_by_savings(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 0.5}, savings=1000
        )

    def test_06_valid_low_capacity_by_time(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=2
        )

    def test_07_invalid_text_income(self):
        self.check_error(
            "Annual income must be a number", annual_income="lots"
        )

    def test_08_invalid_true_expenses(self):
        self.check_error(
            "Monthly expenses must be a number", monthly_expenses=True
        )

    def test_09_invalid_nan_savings(self):
        self.check_error("Savings must be a finite", savings=float("nan"))

    def test_10_invalid_negative_debt(self):
        self.check_error("Debt cannot be negative", debt=-500)

    def test_11_invalid_text_years(self):
        self.check_error("Years must be a whole", years="ten")

    def test_12_invalid_negative_years(self):
        self.check_error("Years must be from", years=-5)

    def test_13_invalid_distant_years(self):
        self.check_error("Years must be from", years=100)


if __name__ == "__main__":
    unittest.main()
