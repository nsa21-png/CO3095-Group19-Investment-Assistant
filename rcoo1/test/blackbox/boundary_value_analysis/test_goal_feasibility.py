"""RHEMA-08 goal_feasibility: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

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


class GoalFeasibilityBoundaries(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    def test_01_growth_zero(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_02_growth_below_zero(self):
        self.check_error("Growth rate cannot", rate=-0.01)

    def test_03_growth_twenty(self):
        self.check(
            {
                "status": "on track",
                "projected": 24883.2,
                "monthly_needed": 0,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(12000, 10000, 5),
            monthly=0,
            rate=20,
        )

    def test_04_growth_above_twenty(self):
        self.check_error("Growth rate must be from", rate=20.01)

    def test_05_monthly_zero(self):
        self.check(
            {
                "status": "save more",
                "projected": 0,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=0,
        )

    def test_06_monthly_below_zero(self):
        self.check_error("Monthly saving cannot", monthly=-0.01)

    def test_07_plan_equals_affordable(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            affordable=200,
        )

    def test_08_plan_just_over_affordable(self):
        self.check_error("more than you can afford", affordable=199.99)

    def test_09_target_reached_exactly(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_10_one_penny_short(self):
        self.check(
            {
                "status": "save more",
                "projected": 12000,
                "monthly_needed": 200.01,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(12000.01, 0, 5),
        )

    def test_11_one_penny_over(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(11999.99, 0, 5),
        )

    def test_12_needed_equals_affordable(self):
        self.check(
            {
                "status": "save more",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=100,
            affordable=200,
        )

    def test_13_needed_just_over_affordable(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 6,
                "warning": "",
            },
            monthly=100,
            affordable=199.99,
        )

    def test_14_reached_in_year_50(self):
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

    def test_15_just_missed_in_year_50(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 12000,
                "monthly_needed": 3000.01,
                "years_needed": None,
                "warning": "",
            },
            goal=goal(180000.01, 0, 5),
        )

    def test_16_one_year_goal(self):
        self.check(
            {
                "status": "on track",
                "projected": 2400,
                "monthly_needed": 200,
                "years_needed": 1,
                "warning": "",
            },
            goal=goal(2400, 0, 1),
        )

    def test_17_fifty_year_goal(self):
        self.check(
            {
                "status": "on track",
                "projected": 120000,
                "monthly_needed": 200,
                "years_needed": 50,
                "warning": "",
            },
            goal=goal(120000, 0, 50),
        )

    def test_18_four_years_with_growth(self):
        self.check(
            {
                "status": "on track",
                "projected": 14641,
                "monthly_needed": 0,
                "years_needed": 4,
                "warning": WARNING,
            },
            goal=goal(12000, 10000, 4),
            monthly=0,
            rate=10,
        )

    def test_19_five_years_with_growth(self):
        self.check(
            {
                "status": "on track",
                "projected": 16105.1,
                "monthly_needed": 0,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(12000, 10000, 5),
            monthly=0,
            rate=10,
        )

    def test_20_four_years_with_the_least_growth(self):
        self.check(
            {
                "status": "on track",
                "projected": 9601.88,
                "monthly_needed": 187.47,
                "years_needed": 4,
                "warning": WARNING,
            },
            goal=goal(9000, 0, 4),
            rate=0.01,
        )


if __name__ == "__main__":
    unittest.main()
