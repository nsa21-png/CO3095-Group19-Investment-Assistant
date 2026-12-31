"""RHEMA-08 goal_feasibility: statement coverage.

Together these inputs run every statement
of the function at least once.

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


class GoalFeasibilityStatements(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    # Condition: rate > 20
    def test_01_growth_too_high(self):
        self.check_error("Growth rate must be from", rate=20.5)

    # Condition: monthly > affordable
    def test_02_plan_costs_too_much(self):
        self.check_error("more than you can afford", monthly=301)

    # Condition: the plan reaches the target
    def test_03_on_track(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    # Condition: the plan falls short, but an affordable amount is enough
    def test_04_save_more(self):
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

    # Condition: the target takes over 50 years
    def test_05_unrealistic(self):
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

    # Condition: the target needs a later deadline, with a deadline under 5
    # years and some growth
    def test_06_extend_deadline_with_a_warning(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 13508.11,
                "monthly_needed": 717.68,
                "years_needed": 2,
                "warning": WARNING,
            },
            goal=goal(20000, 10000, 1),
            rate=10,
        )


if __name__ == "__main__":
    unittest.main()
