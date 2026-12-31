"""RHEMA-09 check_readiness: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational and AOR arithmetic operator replacement, UOI unary operator
insertion and SVR scalar variable replacement.

Mutation score for these mutants = 16 killed / 16 = 100%.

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


class CheckReadinessMutants(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    def test_01_ror(self):
        self.check_killed(
            "amount == 0",
            "amount == 1",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=1,
        )

    def test_02_ror(self):
        self.check_killed(
            "amount > profile.savings",
            "amount >= profile.savings",
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=30000,
        )

    def test_03_ror(self):
        self.check_killed(
            'goal["years"] < MIN',
            'goal["years"] <= MIN',
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(10000, 5)],
        )

    def test_04_aor(self):
        self.check_killed(
            "needed_soon += goal",
            "needed_soon -= goal",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2)],
        )

    def test_05_aor(self):
        self.check_killed(
            "profile.savings - needed_soon",
            "profile.savings + needed_soon",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2)],
        )

    def test_06_aor(self):
        self.check_killed(
            "MONTHS_PER_YEAR - expenses",
            "MONTHS_PER_YEAR + expenses",
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
        )

    def test_07_aor(self):
        self.check_killed(
            "available - amount",
            "available + amount",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=20000,
        )

    def test_08_ror(self):
        self.check_killed(
            "spare < 0",
            "spare <= 0",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(24000, 2000, 30000),
        )

    def test_09_ror(self):
        self.check_killed(
            "debt > 0",
            "debt >= 0",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
        )

    def test_10_ror(self):
        self.check_killed(
            "kept < minimum",
            "kept <= minimum",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=24000,
        )

    def test_11_ror(self):
        self.check_killed(
            "kept < safer",
            "kept <= safer",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=18000,
        )

    def test_12_svr(self):
        self.check_killed(
            "round(MIN_MONTHS_KEPT",
            "round(GOOD_MONTHS_KEPT",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=20000,
        )

    def test_13_ror(self):
        self.check_killed(
            "if years < MIN",
            "if years <= MIN",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=5,
        )

    def test_14_uoi(self):
        self.check_killed(
            "if problems",
            "if not problems",
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=5,
        )

    def test_15_uoi(self):
        self.check_killed(
            "elif warnings",
            "elif not warnings",
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=20000,
        )

    def test_16_aor(self):
        self.check_killed(
            "available - safer",
            "available + safer",
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
        )


if __name__ == "__main__":
    unittest.main()
