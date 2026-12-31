"""RHEMA-03 assess_capacity: statement coverage.

Together these inputs run every statement
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityStatements(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    # Condition: annual_income / 12 < monthly_expenses
    def test_01_overspending(self):
        self.check(
            {"level": "low", "points": 6, "months_covered": 6.7},
            monthly_expenses=3001,
            savings=20000,
        )

    # Condition: 3 <= savings / monthly_expenses < 6 and 0 < debt <= savings
    # and 5 <= years < 10
    def test_02_several_medium_factors(self):
        self.check(
            {"level": "medium", "points": 5, "months_covered": 3.0},
            savings=6000,
            debt=6000,
            years=5,
        )

    # Condition: 0 < annual_income / 12 - monthly_expenses < 0.2 *
    # annual_income / 12 and debt == 0
    def test_03_small_spare_income(self):
        self.check(
            {"level": "high", "points": 7, "months_covered": 6.0},
            monthly_expenses=2500,
            savings=15000,
        )


if __name__ == "__main__":
    unittest.main()
