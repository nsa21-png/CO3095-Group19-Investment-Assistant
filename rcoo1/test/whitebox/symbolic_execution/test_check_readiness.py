"""RHEMA-09 check_readiness: symbolic execution.

The tree and the conditions C1 to C11 and D1 to D5 are in
check_readiness_tree.md. Each test uses one concrete input that satisfies its
path condition.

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


class CheckReadinessSymbolicPaths(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    # P1: type(debt) not in (int, float)
    def test_01_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")

    # P2: not math.isfinite(debt)
    def test_02_debt_is_infinite(self):
        self.check_error("Debt must be a finite", debt=float("inf"))

    # P3: debt < 0
    def test_03_debt_is_negative(self):
        self.check_error("Debt cannot be negative", debt=-1)

    # P4: type(amount) not in (int, float)
    def test_04_amount_is_text(self):
        self.check_error("Amount to invest must be a number", amount="100")

    # P5: not math.isfinite(amount)
    def test_05_amount_is_infinite(self):
        self.check_error(
            "Amount to invest must be a finite", amount=float("inf")
        )

    # P6: amount < 0
    def test_06_amount_is_negative(self):
        self.check_error("Amount to invest cannot be negative", amount=-1)

    # P7: type(years) is not int
    def test_07_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # P8: years < 0
    def test_08_years_too_low(self):
        self.check_error("Years must be from 0 to 60", years=-1)

    # P9: years > 60
    def test_09_years_too_high(self):
        self.check_error("Years must be from 0 to 60", years=61)

    # P10: amount == 0
    def test_10_nothing_to_invest(self):
        self.check_error("above zero", amount=0)

    # P11: amount > profile.savings
    def test_11_more_than_savings(self):
        self.check_error("more than your savings", amount=30001)

    # P12: valid, D1 true, D2 true, D3 true, D5 true
    def test_12_overspending_and_debt_and_low_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            debt=500,
            amount=27000,
            years=2,
        )

    # P13: valid, D1 true, D2 true, D3 true, D5 false
    def test_13_overspending_and_debt_and_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            debt=500,
            amount=27000,
        )

    # P14: valid, D1 true, D2 true, D3 false, D4 true, D5 true
    def test_14_overspending_and_debt_and_thin_savings_and_needed_soon(self):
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

    # P15: valid, D1 true, D2 true, D3 false, D4 true, D5 false
    def test_15_overspending_and_debt_and_thin_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            profile=investor(12000, 2000, 30000),
            goals=[goal(9000, 2), goal(4000, 8)],
            debt=500,
        )

    # P16: valid, D1 true, D2 true, D3 false, D4 false, D5 true
    def test_16_overspending_and_debt_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            debt=500,
            years=2,
        )

    # P17: valid, D1 true, D2 true, D3 false, D4 false, D5 false
    def test_17_overspending_and_debt(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            debt=500,
        )

    # P18: valid, D1 true, D2 false, D3 true, D5 true
    def test_18_overspending_and_low_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            amount=27000,
            years=2,
        )

    # P19: valid, D1 true, D2 false, D3 true, D5 false
    def test_19_overspending_and_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            amount=27000,
        )

    # P20: valid, D1 true, D2 false, D3 false, D4 true, D5 true
    def test_20_overspending_and_thin_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, NEEDED_SOON],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            profile=investor(12000, 2000, 30000),
            goals=[goal(9000, 2), goal(4000, 8)],
            years=2,
        )

    # P21: valid, D1 true, D2 false, D3 false, D4 true, D5 false
    def test_21_overspending_and_thin_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            profile=investor(12000, 2000, 30000),
            goals=[goal(9000, 2), goal(4000, 8)],
        )

    # P22: valid, D1 true, D2 false, D3 false, D4 false, D5 true
    def test_22_overspending_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
            years=2,
        )

    # P23: valid, D1 true, D2 false, D3 false, D4 false, D5 false
    def test_23_overspending(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
        )

    # P24: valid, D1 false, D2 true, D3 true, D5 true
    def test_24_debt_and_low_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT, LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=500,
            amount=27000,
            years=2,
        )

    # P25: valid, D1 false, D2 true, D3 true, D5 false
    def test_25_debt_and_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT, LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=500,
            amount=27000,
        )

    # P26: valid, D1 false, D2 true, D3 false, D4 true, D5 true
    def test_26_debt_and_thin_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT, NEEDED_SOON],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
            debt=500,
            years=2,
        )

    # P27: valid, D1 false, D2 true, D3 false, D4 true, D5 false
    def test_27_debt_and_thin_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
            debt=500,
        )

    # P28: valid, D1 false, D2 true, D3 false, D4 false, D5 true
    def test_28_debt_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=500,
            years=2,
        )

    # P29: valid, D1 false, D2 true, D3 false, D4 false, D5 false
    def test_29_debt(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=500,
        )

    # P30: valid, D1 false, D2 false, D3 true, D5 true
    def test_30_low_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS, NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=27000,
            years=2,
        )

    # P31: valid, D1 false, D2 false, D3 true, D5 false
    def test_31_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=27000,
        )

    # P32: valid, D1 false, D2 false, D3 false, D4 true, D5 true
    def test_32_thin_savings_and_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
            years=2,
        )

    # P33: valid, D1 false, D2 false, D3 false, D4 true, D5 false
    def test_33_thin_savings(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
        )

    # P34: valid, D1 false, D2 false, D3 false, D4 false, D5 true
    def test_34_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=2,
        )

    # P35: valid, D1 false, D2 false, D3 false, D4 false, D5 false
    def test_35_no_problems(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )


if __name__ == "__main__":
    unittest.main()
