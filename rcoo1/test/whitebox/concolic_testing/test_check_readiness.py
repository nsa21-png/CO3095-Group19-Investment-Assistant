"""RHEMA-09 check_readiness: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See check_readiness_trace.md.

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


class CheckReadinessConcolic(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    # Seed run, path P35
    def test_01_no_problems(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            }
        )

    # Run 1 with D5 made true: path P34
    def test_02_needed_soon(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=2,
        )

    # Run 1 with D4 made true: path P32
    def test_03_thin_savings_and_needed_soon(self):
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

    # Run 3 with D5 made false: path P33
    def test_04_thin_savings(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 2), goal(4000, 8)],
        )

    # Run 1 with D3 made true: path P30
    def test_05_low_savings_and_needed_soon(self):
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

    # Run 5 with D5 made false: path P31
    def test_06_low_savings(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=27000,
        )

    # Run 1 with D2 made true: path P24
    def test_07_debt_and_low_savings_and_needed_soon(self):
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

    # Run 7 with D5 made false: path P25
    def test_08_debt_and_low_savings(self):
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

    # Run 7 with D3 made false: path P26
    def test_09_debt_and_thin_savings_and_needed_soon(self):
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

    # Run 9 with D5 made false: path P27
    def test_10_debt_and_thin_savings(self):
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

    # Run 9 with D4 made false: path P28
    def test_11_debt_and_needed_soon(self):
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

    # Run 11 with D5 made false: path P29
    def test_12_debt(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=500,
        )

    # Run 1 with D1 made true: path P12
    def test_13_overspending_and_debt_and_low_savings_and_needed_soon(self):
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

    # Run 13 with D5 made false: path P13
    def test_14_overspending_and_debt_and_low_savings(self):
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

    # Run 13 with D3 made false: path P14
    def test_15_overspending_and_debt_and_thin_savings_and_needed_soon(self):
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

    # Run 15 with D5 made false: path P15
    def test_16_overspending_and_debt_and_thin_savings(self):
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

    # Run 15 with D4 made false: path P16
    def test_17_overspending_and_debt_and_needed_soon(self):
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

    # Run 17 with D5 made false: path P17
    def test_18_overspending_and_debt(self):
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

    # Run 13 with D2 made false: path P18
    def test_19_overspending_and_low_savings_and_needed_soon(self):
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

    # Run 19 with D5 made false: path P19
    def test_20_overspending_and_low_savings(self):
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

    # Run 19 with D3 made false: path P20
    def test_21_overspending_and_thin_savings_and_needed_soon(self):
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

    # Run 21 with D5 made false: path P21
    def test_22_overspending_and_thin_savings(self):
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

    # Run 21 with D4 made false: path P22
    def test_23_overspending_and_needed_soon(self):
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

    # Run 23 with D5 made false: path P23
    def test_24_overspending(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
        )

    # Run 1 with C11 made true: path P11
    def test_25_more_than_savings(self):
        self.check_error("more than your savings", amount=30001)

    # Run 1 with C10 made true: path P10
    def test_26_nothing_to_invest(self):
        self.check_error("above zero", amount=0)

    # Run 1 with C9 made true: path P9
    def test_27_years_too_high(self):
        self.check_error("Years must be from 0 to 60", years=61)

    # Run 1 with C8 made true: path P8
    def test_28_years_too_low(self):
        self.check_error("Years must be from 0 to 60", years=-1)

    # Run 1 with C7 made true: path P7
    def test_29_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Run 1 with C6 made true: path P6
    def test_30_amount_is_negative(self):
        self.check_error("Amount to invest cannot be negative", amount=-1)

    # Run 1 with C5 made true: path P5
    def test_31_amount_is_infinite(self):
        self.check_error(
            "Amount to invest must be a finite", amount=float("inf")
        )

    # Run 1 with C4 made true: path P4
    def test_32_amount_is_text(self):
        self.check_error("Amount to invest must be a number", amount="100")

    # Run 1 with C3 made true: path P3
    def test_33_debt_is_negative(self):
        self.check_error("Debt cannot be negative", debt=-1)

    # Run 1 with C2 made true: path P2
    def test_34_debt_is_infinite(self):
        self.check_error("Debt must be a finite", debt=float("inf"))

    # Run 1 with C1 made true: path P1
    def test_35_debt_is_text(self):
        self.check_error("Debt must be a number", debt="100")


if __name__ == "__main__":
    unittest.main()
