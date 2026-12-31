"""RHEMA-09 check_readiness: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import random
import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.readiness import check_readiness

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


class CheckReadinessRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def random_input(self):
        """Return money, goals and a plan that are always allowed."""
        goals = [
            goal(self.rng.randint(0, 3000), self.rng.randint(1, 10))
            for _ in range(self.rng.randint(0, 4))
        ]
        savings = self.rng.randint(1, 60000)
        profile = investor(
            self.rng.randint(0, 100000), self.rng.randint(0, 4000), savings
        )
        return (
            profile,
            goals,
            self.rng.choice([0, 0, 500]),
            self.rng.randint(1, savings),
            self.rng.randint(0, 60),
        )

    def test_random_status(self):
        """Compare with the rules written as one separate check."""
        for _ in range(300):
            data = self.random_input()
            profile, goals, debt, amount, years = data
            left = (
                profile.savings
                - amount
                - sum(item["saved"] for item in goals if item["years"] <= 4)
            )
            expenses = profile.monthly_expenses
            if (
                profile.annual_income < 12 * expenses
                or debt
                or years <= 4
                or left < 3 * expenses
            ):
                expected = "not ready"
            elif left < 6 * expenses:
                expected = "nearly ready"
            else:
                expected = "ready"
            self.assertEqual(check_readiness(*data)["status"], expected, data)

    def test_random_safe_amount(self):
        """Investing the safe amount must never give a savings message."""
        for _ in range(300):
            profile, goals, debt, _, years = self.random_input()
            safe = check_readiness(profile, goals, debt, 1, years)[
                "safe_amount"
            ]
            if safe > 0:
                result = check_readiness(profile, goals, debt, safe, years)
                self.assertNotIn(LOW_SAVINGS, result["problems"])
                self.assertEqual(result["warnings"], [])

    def test_random_amounts_that_are_not_allowed(self):
        """Investing nothing, or more than the savings, must be rejected."""
        for _ in range(100):
            profile, goals, debt, _, years = self.random_input()
            for amount in (0, profile.savings + self.rng.randint(1, 1000)):
                with self.assertRaises(ValueError):
                    check_readiness(profile, goals, debt, amount, years)


if __name__ == "__main__":
    unittest.main()
