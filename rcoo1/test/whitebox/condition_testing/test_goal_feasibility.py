"""RHEMA-08 goal_feasibility: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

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


class GoalFeasibilityConditions(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    def test_01_soon_true_and_growth_true(self):
        self.check(
            {
                "status": "on track",
                "projected": 12100,
                "monthly_needed": 0,
                "years_needed": 2,
                "warning": WARNING,
            },
            goal=goal(12000, 10000, 2),
            monthly=0,
            rate=10,
        )

    def test_02_soon_true_and_growth_false(self):
        self.check(
            {
                "status": "on track",
                "projected": 4800,
                "monthly_needed": 200,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(4800, 0, 2),
        )

    def test_03_soon_false_and_growth_true(self):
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

    def test_04_soon_false_and_growth_false(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_05_loop_ends_as_target_is_reached(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 400,
                "years_needed": 7,
                "warning": "",
            },
            goal=goal(24000, 0, 5),
        )

    def test_06_loop_ends_at_the_50_year_limit(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 12000,
                "monthly_needed": 16666.67,
                "years_needed": None,
                "warning": "",
            },
            goal=goal(1000000, 0, 5),
        )

    def test_07_target_reached_at_the_50_year_limit(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 3000,
                "years_needed": 50,
                "warning": "",
            },
            goal=goal(180000, 0, 5),
        )

    def test_08_on_track_true(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_09_on_track_false_and_save_more_true(self):
        self.check(
            {
                "status": "save more",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=100,
        )

    def test_10_on_track_and_save_more_both_false(self):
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

    def test_11_growth_too_high_true(self):
        self.check_error("Growth rate must be from", rate=25)

    def test_12_plan_over_affordable_true(self):
        self.check_error("more than you can afford", monthly=400)


if __name__ == "__main__":
    unittest.main()
