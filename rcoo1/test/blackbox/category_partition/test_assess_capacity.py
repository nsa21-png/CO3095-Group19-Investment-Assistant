"""RHEMA-03 assess_capacity: category partition.

The tests follow the frames in assess_capacity_frames.txt, which come from
the categories and choices in assess_capacity.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityCategories(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    # Frame 1 <single>. Months of expenses saved: 3 up to 6
    def test_01_months_of_expenses_saved_3_up_to_6(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 4.0}, savings=8000
        )

    # Frame 2 <single>. Months of expenses saved: Under 3
    def test_02_months_of_expenses_saved_under_3(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 1.0}, savings=2000
        )

    # Frame 3 <single>. Months of expenses saved: No expenses
    def test_03_months_of_expenses_saved_no_expenses(self):
        self.check(
            {"level": "high", "points": 8, "months_covered": float("inf")},
            monthly_expenses=0,
        )

    # Frame 4 <single>. Spare income: Under a fifth
    def test_04_spare_income_under_a_fifth(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.9},
            monthly_expenses=2900,
            savings=20000,
        )

    # Frame 5 <single>. Spare income: None
    def test_05_spare_income_none(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.7},
            monthly_expenses=3000,
            savings=20000,
        )

    # Frame 6 <single>. Spare income: Overspending
    def test_06_spare_income_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=20000,
        )

    # Frame 7 <single>. Debt: Up to savings
    def test_07_debt_up_to_savings(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0}, debt=4000
        )

    # Frame 8 <single>. Debt: More than savings
    def test_08_debt_more_than_savings(self):
        self.check(
            {"level": "medium", "points": 6, "months_covered": 6.0}, debt=50000
        )

    # Frame 9 <error>. Debt: Negative
    def test_09_debt_negative(self):
        self.check_error("Debt cannot", debt=-1)

    # Frame 10 <error>. Debt: Not a number
    def test_10_debt_not_a_number(self):
        self.check_error("Debt must be a number", debt=None)

    # Frame 11 <single>. Years: 5 to 9
    def test_11_years_5_to_9(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0}, years=6
        )

    # Frame 12 <single>. Years: Under 5
    def test_12_years_under_5(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.0}, years=1
        )

    # Frame 13 <error>. Years: Outside 0 to 60
    def test_13_years_outside_0_to_60(self):
        self.check_error("Years must be from", years=75)

    # Frame 14 <error>. Years: Not whole
    def test_14_years_not_whole(self):
        self.check_error("Years must be a whole", years=7.5)

    # Frame 15. First choice of every category
    def test_15_all_first_choices(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})


if __name__ == "__main__":
    unittest.main()
