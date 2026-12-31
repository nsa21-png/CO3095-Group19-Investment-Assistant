"""RHEMA-09 check_readiness: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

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


class CheckReadinessBoundaries(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    def test_01_amount_zero(self):
        self.check_error("above zero", amount=0)

    def test_02_smallest_amount(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=0.01,
        )

    def test_03_amount_equal_to_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=30000,
        )

    def test_04_amount_just_over_savings(self):
        self.check_error("more than your savings", amount=30000.01)

    def test_05_debt_below_zero(self):
        self.check_error("Debt cannot", debt=-0.01)

    def test_06_debt_zero(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    def test_07_smallest_debt(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=0.01,
        )

    def test_08_just_under_three_months_kept(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=24000.01,
        )

    def test_09_exactly_three_months_kept(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=24000,
        )

    def test_10_just_under_six_months_kept(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=18000.01,
        )

    def test_11_exactly_six_months_kept(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=18000,
        )

    def test_12_income_just_below_expenses(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(23999, 2000, 30000),
        )

    def test_13_income_equals_expenses(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(24000, 2000, 30000),
        )

    def test_14_income_just_above_expenses(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(24001, 2000, 30000),
        )

    def test_15_years_below_zero(self):
        self.check_error("Years must be from", years=-1)

    def test_16_years_zero(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=0,
        )

    def test_17_years_four(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=4,
        )

    def test_18_years_five(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=5,
        )

    def test_19_years_sixty(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=60,
        )

    def test_20_years_sixty_one(self):
        self.check_error("Years must be from", years=61)

    def test_21_goal_in_four_years(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 8000,
            },
            goals=[goal(10000, 4)],
        )

    def test_22_goal_in_five_years(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(10000, 5)],
        )


if __name__ == "__main__":
    unittest.main()
