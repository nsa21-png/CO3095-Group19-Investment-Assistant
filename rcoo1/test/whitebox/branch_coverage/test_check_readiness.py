"""RHEMA-09 check_readiness: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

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


class CheckReadinessBranches(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    # Condition: type(debt) not in (int, float)
    def test_01_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")

    # Condition: type(amount) not in (int, float)
    def test_02_amount_is_text(self):
        self.check_error("Amount to invest must be a number", amount="100")

    # Condition: type(years) is not int
    def test_03_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Condition: amount == 0
    def test_04_nothing_to_invest(self):
        self.check_error("above zero", amount=0)

    # Condition: amount > profile.savings
    def test_05_more_than_savings(self):
        self.check_error("more than your savings", amount=30001)

    # Condition: valid, no problems
    def test_06_no_problems(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    # Condition: valid, thin savings
    def test_07_thin_savings(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
        )

    # Condition: valid, low savings
    def test_08_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=27000,
        )

    # Condition: valid, overspending and debt and thin savings and needed soon
    def test_09_overspending_and_debt_and_thin_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, NEEDED_SOON],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            profile=investor(12000, 2000, 30000),
            goals=[goal(9000, 2), goal(4000, 8)],
            debt=500,
            years=2,
        )


if __name__ == "__main__":
    unittest.main()
