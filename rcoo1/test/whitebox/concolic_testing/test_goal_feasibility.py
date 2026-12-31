"""RHEMA-08 goal_feasibility: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See goal_feasibility_trace.md.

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


class GoalFeasibilityConcolic(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    # Seed run, path P14
    def test_01_on_track(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    # Run 1 with D4 made true: path P12
    def test_02_on_track_with_a_warning(self):
        self.check(
            {
                "status": "on track",
                "projected": 13508.11,
                "monthly_needed": 79.75,
                "years_needed": 1,
                "warning": WARNING,
            },
            goal=goal(12000, 10000, 1),
            rate=10,
        )

    # Run 2 with D5 made false: path P13
    def test_03_on_track_but_soon(self):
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

    # Run 1 with D1 made false: path P15
    def test_04_save_more_with_a_warning(self):
        self.check(
            {
                "status": "save more",
                "projected": 12254.05,
                "monthly_needed": 159.49,
                "years_needed": 1,
                "warning": WARNING,
            },
            goal=goal(13000, 10000, 1),
            monthly=100,
            rate=10,
        )

    # Run 4 with D5 made false: path P16
    def test_05_save_more_but_soon(self):
        self.check(
            {
                "status": "save more",
                "projected": 2400,
                "monthly_needed": 200,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(4800, 0, 2),
            monthly=100,
        )

    # Run 4 with D4 made false: path P17
    def test_06_save_more(self):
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

    # Run 4 with D2 made false: path P18
    def test_07_extend_deadline_with_a_warning(self):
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

    # Run 7 with D5 made false: path P19
    def test_08_extend_deadline_but_soon(self):
        self.check(
            {
                "status": "extend deadline",
                "projected": 4800,
                "monthly_needed": 500,
                "years_needed": 4,
                "warning": "",
            },
            goal=goal(12000, 0, 2),
        )

    # Run 7 with D4 made false: path P20
    def test_09_extend_deadline(self):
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

    # Run 7 with D3 made false: path P21
    def test_10_unrealistic_with_a_warning(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 13508.11,
                "monthly_needed": 716795.49,
                "years_needed": None,
                "warning": WARNING,
            },
            goal=goal(9000000, 10000, 1),
            rate=10,
        )

    # Run 10 with D5 made false: path P22
    def test_11_unrealistic_but_soon(self):
        self.check(
            {
                "status": "unrealistic",
                "projected": 4800,
                "monthly_needed": 41666.67,
                "years_needed": None,
                "warning": "",
            },
            goal=goal(1000000, 0, 2),
        )

    # Run 10 with D4 made false: path P23
    def test_12_unrealistic(self):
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

    # Run 1 with C11 made true: path P11
    def test_13_plan_costs_too_much(self):
        self.check_error("more than you can afford", monthly=301)

    # Run 1 with C10 made true: path P10
    def test_14_growth_too_high(self):
        self.check_error("Growth rate must be from", rate=20.5)

    # Run 1 with C9 made true: path P9
    def test_15_rate_is_negative(self):
        self.check_error("Growth rate cannot be negative", rate=-1)

    # Run 1 with C8 made true: path P8
    def test_16_rate_is_infinite(self):
        self.check_error("Growth rate must be a finite", rate=float("inf"))

    # Run 1 with C7 made true: path P7
    def test_17_rate_is_text(self):
        self.check_error("Growth rate must be a number", rate="100")

    # Run 1 with C6 made true: path P6
    def test_18_affordable_is_negative(self):
        self.check_error("Affordable saving cannot be negative", affordable=-1)

    # Run 1 with C5 made true: path P5
    def test_19_affordable_is_infinite(self):
        self.check_error(
            "Affordable saving must be a finite", affordable=float("inf")
        )

    # Run 1 with C4 made true: path P4
    def test_20_affordable_is_text(self):
        self.check_error(
            "Affordable saving must be a number", affordable="100"
        )

    # Run 1 with C3 made true: path P3
    def test_21_monthly_is_negative(self):
        self.check_error("Monthly saving cannot be negative", monthly=-1)

    # Run 1 with C2 made true: path P2
    def test_22_monthly_is_infinite(self):
        self.check_error(
            "Monthly saving must be a finite", monthly=float("inf")
        )

    # Run 1 with C1 made true: path P1
    def test_23_monthly_is_text(self):
        self.check_error("Monthly saving must be a number", monthly="100")


if __name__ == "__main__":
    unittest.main()
