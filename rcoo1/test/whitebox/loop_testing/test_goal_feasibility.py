"""RHEMA-08 goal_feasibility: loop testing.

The first loop runs once a month until the deadline, so 12 to 600 times.
The second loop adds one month at a time until the target is reached or 50
years have passed. It only starts when the deadline is too soon, so it is
either skipped or runs at least 13 times.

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


class GoalFeasibilityLoops(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    def test_01_first_loop_runs_12_times(self):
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

    def test_02_first_loop_runs_24_times(self):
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

    def test_03_first_loop_runs_600_times(self):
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

    def test_04_second_loop_is_skipped(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    def test_05_second_loop_runs_13_times(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 2400,
                "monthly_needed": 325,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(3900, 0, 1),
        )

    def test_06_second_loop_runs_24_times(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 2400,
                "monthly_needed": 600,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(7200, 0, 1),
        )

    def test_07_second_loop_runs_25_times(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 2400,
                "monthly_needed": 625,
                "years_needed": 3,
                "warning": "",
            },
            goal=goal(7500, 0, 1),
        )

    def test_08_second_loop_runs_599_times(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 2995,
                "years_needed": 50,
                "warning": "",
            },
            goal=goal(179700, 0, 5),
        )

    def test_09_second_loop_runs_600_times(self):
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

    def test_10_second_loop_stops_without_reaching(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 12000,
                "monthly_needed": 3333.34,
                "years_needed": None,
                "warning": "",
            },
            goal=goal(200000, 0, 5),
        )


if __name__ == "__main__":
    unittest.main()
