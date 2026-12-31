"""RHEMA-08 goal_feasibility: symbolic execution.

The tree and the conditions C1 to C11 and D1 to D5 are in
goal_feasibility_tree.md. Each test uses one concrete input that satisfies its
path condition.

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


class GoalFeasibilitySymbolicPaths(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    # P1: type(monthly) not in (int, float)
    def test_01_monthly_is_text(self):
        self.check_error("Monthly saving must be a number", monthly="100")

    # P2: not math.isfinite(monthly)
    def test_02_monthly_is_infinite(self):
        self.check_error(
            "Monthly saving must be a finite", monthly=float("inf")
        )

    # P3: monthly < 0
    def test_03_monthly_is_negative(self):
        self.check_error("Monthly saving cannot be negative", monthly=-1)

    # P4: type(affordable) not in (int, float)
    def test_04_affordable_is_text(self):
        self.check_error(
            "Affordable saving must be a number", affordable="100"
        )

    # P5: not math.isfinite(affordable)
    def test_05_affordable_is_infinite(self):
        self.check_error(
            "Affordable saving must be a finite", affordable=float("inf")
        )

    # P6: affordable < 0
    def test_06_affordable_is_negative(self):
        self.check_error("Affordable saving cannot be negative", affordable=-1)

    # P7: type(rate) not in (int, float)
    def test_07_rate_is_text(self):
        self.check_error("Growth rate must be a number", rate="100")

    # P8: not math.isfinite(rate)
    def test_08_rate_is_infinite(self):
        self.check_error("Growth rate must be a finite", rate=float("inf"))

    # P9: rate < 0
    def test_09_rate_is_negative(self):
        self.check_error("Growth rate cannot be negative", rate=-1)

    # P10: rate > 20
    def test_10_growth_too_high(self):
        self.check_error("Growth rate must be from", rate=20.5)

    # P11: monthly > affordable
    def test_11_plan_costs_too_much(self):
        self.check_error("more than you can afford", monthly=301)

    # P12: valid, D1 true, D4 true, D5 true
    def test_12_on_track_with_a_warning(self):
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

    # P13: valid, D1 true, D4 true, D5 false
    def test_13_on_track_but_soon(self):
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

    # P14: valid, D1 true, D4 false
    def test_14_on_track(self):
        self.check(
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            }
        )

    # P15: valid, D1 false, D2 true, D4 true, D5 true
    def test_15_save_more_with_a_warning(self):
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

    # P16: valid, D1 false, D2 true, D4 true, D5 false
    def test_16_save_more_but_soon(self):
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

    # P17: valid, D1 false, D2 true, D4 false
    def test_17_save_more(self):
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

    # P18: valid, D1 false, D2 false, D3 true, D4 true, D5 true
    def test_18_extend_deadline_with_a_warning(self):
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

    # P19: valid, D1 false, D2 false, D3 true, D4 true, D5 false
    def test_19_extend_deadline_but_soon(self):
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

    # P20: valid, D1 false, D2 false, D3 true, D4 false
    def test_20_extend_deadline(self):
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

    # P21: valid, D1 false, D2 false, D3 false, D4 true, D5 true
    def test_21_unrealistic_with_a_warning(self):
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

    # P22: valid, D1 false, D2 false, D3 false, D4 true, D5 false
    def test_22_unrealistic_but_soon(self):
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

    # P23: valid, D1 false, D2 false, D3 false, D4 false
    def test_23_unrealistic(self):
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


if __name__ == "__main__":
    unittest.main()
