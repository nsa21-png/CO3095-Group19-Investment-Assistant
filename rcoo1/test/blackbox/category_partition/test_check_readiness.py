"""RHEMA-09 check_readiness: category partition.

The tests follow the frames in check_readiness_frames.txt, which come from
the categories and choices in check_readiness.tsl.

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


class CheckReadinessCategories(FunctionTestCase):

    function = staticmethod(check_readiness)
    seed = {
        "profile": investor(36000, 2000, 30000),
        "goals": [],
        "debt": 0,
        "amount": 10000,
        "years": 10,
    }

    # Frame 1 <single>. Spare income: Below zero
    def test_01_spare_income_below_zero(self):
        self.check(
            {
                "status": "not ready",
                "problems": [OVERSPENDING],
                "warnings": [],
                "safe_amount": 18000,
            },
            profile=investor(12000, 2000, 30000),
        )

    # Frame 2 <single>. Goals: All 5 years or more away
    def test_02_goals_all_5_years_or_more_away(self):
        self.check(
            {
                "status": "ready",
                "problems": [],
                "warnings": [],
                "safe_amount": 18000,
            },
            goals=[goal(9000, 10)],
        )

    # Frame 3 <single>. Goals: Some under 5 years away
    def test_03_goals_some_under_5_years_away(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 9000,
            },
            goals=[goal(9000, 1), goal(3000, 10)],
        )

    # Frame 4 <single>. Debt: Some
    def test_04_debt_some(self):
        self.check(
            {
                "status": "not ready",
                "problems": [DEBT],
                "warnings": [],
                "safe_amount": 18000,
            },
            debt=2500,
        )

    # Frame 5 <error>. Debt: Negative
    def test_05_debt_negative(self):
        self.check_error("Debt cannot", debt=-1)

    # Frame 6 <error>. Debt: Not a number
    def test_06_debt_not_a_number(self):
        self.check_error("Debt must be a number", debt=None)

    # Frame 7 <single>. Savings kept: 3 up to 6 months
    def test_07_savings_kept_3_up_to_6_months(self):
        self.check(
            {
                "status": "nearly ready",
                "problems": [],
                "warnings": [THIN_SAVINGS],
                "safe_amount": 18000,
            },
            amount=21000,
        )

    # Frame 8 <single>. Savings kept: Under 3 months
    def test_08_savings_kept_under_3_months(self):
        self.check(
            {
                "status": "not ready",
                "problems": [LOW_SAVINGS],
                "warnings": [],
                "safe_amount": 18000,
            },
            amount=25000,
        )

    # Frame 9 <error>. Amount: Zero
    def test_09_amount_zero(self):
        self.check_error("above zero", amount=0)

    # Frame 10 <error>. Amount: Over savings
    def test_10_amount_over_savings(self):
        self.check_error("more than your savings", amount=40000)

    # Frame 11 <error>. Amount: Not a number
    def test_11_amount_not_a_number(self):
        self.check_error("Amount to invest must be a number", amount="5000")

    # Frame 12 <single>. Years: Under 5
    def test_12_years_under_5(self):
        self.check(
            {
                "status": "not ready",
                "problems": [NEEDED_SOON],
                "warnings": [],
                "safe_amount": 18000,
            },
            years=3,
        )

    # Frame 13 <error>. Years: Outside 0 to 60
    def test_13_years_outside_0_to_60(self):
        self.check_error("Years must be from", years=65)

    # Frame 14 <error>. Years: Not whole
    def test_14_years_not_whole(self):
        self.check_error("Years must be a whole", years=6.5)

    # Frame 15. First choice of every category
    def test_15_all_first_choices(self):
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
