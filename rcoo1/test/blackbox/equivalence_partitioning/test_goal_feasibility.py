"""RHEMA-08 goal_feasibility: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.goal_feasibility import goal_feasibility
from rcoo1.test.function_checks import FunctionTestCase

WARNING = "Money needed within 5 years is usually safer in savings."


def goal(target, saved, years):
    """Return a goal like the ones made by add_goal."""
    return {
        "name": "House",
        "target": target,
        "saved": saved,
        "years": years,
        "priority": "high",
    }


class GoalFeasibilityPartitions(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    def test_01_seed_input(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_02_valid_on_track(self):
        self.check(
            {
                "status": "on track",
                "projected": 15000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=250,
        )

    def test_03_valid_save_more(self):
        self.check(
            {
                "status": "save more",
                "projected": 9000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=150,
        )

    def test_04_valid_extend_deadline(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 500,
                "years_needed": 9,
                "warning": "",
            },
            goal=goal(30000, 0, 5),
        )

    def test_05_valid_unrealistic(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 0,
                "monthly_needed": 200,
                "years_needed": None,
                "warning": "",
            },
            monthly=0,
            affordable=0,
        )

    def test_06_valid_some_saved(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 100,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(12000, 6000, 5),
            monthly=100,
        )

    def test_07_valid_growth_on_a_long_goal(self):
        self.check(
            {
                "status": "on track",
                "projected": 16105.1,
                "monthly_needed": 0,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(15000, 10000, 5),
            monthly=0,
            rate=10,
        )

    def test_08_valid_growth_on_a_short_goal(self):
        self.check(
            {
                "status": "on track",
                "projected": 13310,
                "monthly_needed": 0,
                "years_needed": 3,
                "warning": WARNING,
            },
            goal=goal(12000, 10000, 3),
            monthly=0,
            rate=10,
        )

    def test_09_invalid_monthly_text(self):
        self.check_error("Monthly saving must be a number", monthly="200")

    def test_10_invalid_monthly_negative(self):
        self.check_error("Monthly saving cannot", monthly=-50)

    def test_11_invalid_affordable_none(self):
        self.check_error("Affordable saving must be", affordable=None)

    def test_12_invalid_growth_nan(self):
        self.check_error("Growth rate must be a finite", rate=float("nan"))

    def test_13_invalid_growth_negative(self):
        self.check_error("Growth rate cannot", rate=-3)

    def test_14_invalid_growth_too_high(self):
        self.check_error("Growth rate must be from", rate=50)

    def test_15_invalid_plan_above_affordable(self):
        self.check_error("more than you can afford", monthly=900)


if __name__ == "__main__":
    unittest.main()
