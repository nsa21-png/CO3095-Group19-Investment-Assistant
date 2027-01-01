"""RHEMA-09 check_readiness: loop testing.

The loop runs once for each goal and adds up the money that is needed
within 5 years. An investor can have from zero to ten goals.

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


class CheckReadinessLoops(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    def test_01_no_goals(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    def test_02_one_goal_that_is_soon(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2)],
        )

    def test_03_one_goal_that_is_later(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(9000, 8)],
        )

    def test_04_two_goals_both_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 3000,
            },
            goals=[goal(9000, 2), goal(6000, 3)],
        )

    def test_05_two_goals_and_only_the_last_is_soon(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 8), goal(9000, 1)],
        )

    def test_06_two_goals_and_only_the_first_is_soon(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 1), goal(9000, 8)],
        )

    def test_07_nine_goals(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
            ],
        )

    def test_08_ten_goals(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 8000,
            },
            goals=[
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
            ],
        )

    def test_09_ten_goals_with_problems_elsewhere(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 8000,
            },
            profile=investor(12000, 2000, 30000),
            goals=[
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
                goal(1000, 2),
            ],
            debt=50,
            amount=15000,
            years=1,
        )


if __name__ == "__main__":
    unittest.main()
