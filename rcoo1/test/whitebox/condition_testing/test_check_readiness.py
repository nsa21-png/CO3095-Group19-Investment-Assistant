"""RHEMA-09 check_readiness: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.readiness import check_readiness
from rcoo1.test.function_checks import FunctionTestCase

OVERSPENDING = "You spend more than you earn."
DEBT = "Pay off your high-interest debt first."
LOW_SAVINGS = "Keep 3 months of expenses, plus money for goals."
THIN_SAVINGS = "Keeping 6 months of expenses would be safer."
NEEDED_SOON = "You may need this money within 5 years."


def investor(income, expenses, savings):
    """Return a profile with this money."""
    return create_profile("Alex", 30, income, expenses, savings, "beginner")


def goal(saved, years):
    """Return a goal like the ones made by add_goal."""
    return {
        "name": "House",
        "target": 50000,
        "saved": saved,
        "years": years,
        "priority": "high",
    }


class CheckReadinessConditions(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    def test_01_spare_below_zero_true(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(18000, 2000, 30000),
        )

    def test_02_spare_below_zero_false(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    def test_03_debt_true(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=10,
        )

    def test_04_goal_is_soon_true(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2)],
        )

    def test_05_goal_is_soon_false(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(9000, 7)],
        )

    def test_06_under_three_months_true(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=26000,
        )

    def test_07_under_three_months_false_and_under_six_true(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=19000,
        )

    def test_08_under_three_and_six_months_both_false(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=17000,
        )

    def test_09_years_under_five_true(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=1,
        )

    def test_10_problems_true_and_warnings_false(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=10,
        )

    def test_11_problems_and_warnings_both_true(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            debt=10,
            amount=19000,
        )

    def test_12_problems_false_and_warnings_true(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=20000,
        )

    def test_13_amount_is_zero_true(self):
        self.check_error("above zero", amount=0)

    def test_14_amount_over_savings_true(self):
        self.check_error("more than your savings", amount=30500)

    def test_15_years_low_bound_true(self):
        self.check_error("Years must be from", years=-3)

    def test_16_years_high_bound_true(self):
        self.check_error("Years must be from", years=61)


if __name__ == "__main__":
    unittest.main()
