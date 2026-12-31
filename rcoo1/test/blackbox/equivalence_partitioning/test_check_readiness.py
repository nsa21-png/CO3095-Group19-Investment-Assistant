"""RHEMA-09 check_readiness: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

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


class CheckReadinessPartitions(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    def test_01_seed_input(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    def test_02_valid_ready(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 38000,
            },
            profile=investor(36000, 2000, 50000),
        )

    def test_03_valid_nearly_ready(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=20000,
        )

    def test_04_valid_not_ready(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=3000,
        )

    def test_05_valid_every_problem(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            debt=500,
            amount=29000,
            years=1,
        )

    def test_06_valid_problem_and_warning(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            debt=100,
            amount=20000,
        )

    def test_07_valid_goal_that_is_soon(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 10000,
            },
            goals=[goal(8000, 3)],
        )

    def test_08_valid_goal_that_is_later(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(8000, 9)],
        )

    def test_09_invalid_debt_text(self):
        self.check_error("Debt must be a number", debt="none")

    def test_10_invalid_debt_negative(self):
        self.check_error("Debt cannot", debt=-20)

    def test_11_invalid_amount_infinite(self):
        self.check_error(
            "Amount to invest must be a finite", amount=float("inf")
        )

    def test_12_invalid_amount_zero(self):
        self.check_error("above zero", amount=0)

    def test_13_invalid_amount_over_savings(self):
        self.check_error("more than your savings", amount=90000)

    def test_14_invalid_years_text(self):
        self.check_error("Years must be a whole", years="10")

    def test_15_invalid_years(self):
        self.check_error("Years must be from", years=200)


if __name__ == "__main__":
    unittest.main()
