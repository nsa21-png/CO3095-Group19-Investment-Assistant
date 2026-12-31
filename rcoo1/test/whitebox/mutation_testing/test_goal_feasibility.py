"""RHEMA-08 goal_feasibility: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
and SVR scalar variable replacement.

Mutation score for these mutants = 16 killed / 16 = 100%.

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


class GoalFeasibilityMutants(FunctionTestCase):

    function = staticmethod(goal_feasibility)
    seed = {
        "goal": goal(12000, 0, 5),
        "monthly": 200,
        "affordable": 300,
        "rate": 0,
    }

    def test_01_ror(self):
        self.check_killed(
            "rate > MAX_GROWTH_RATE",
            "rate >= MAX_GROWTH_RATE",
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

    def test_02_ror(self):
        self.check_killed(
            "monthly > affordable",
            "monthly >= affordable",
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            affordable=200,
        )

    def test_03_aor(self):
        self.check_killed(
            "projected * growth + monthly",
            "projected * growth - monthly",
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
        )

    def test_04_aor(self):
        self.check_killed(
            "one_pound * growth + 1",
            "one_pound * growth + 2",
            {
                "status": "save more",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=100,
        )

    def test_05_aor(self):
        self.check_killed(
            "target - projected",
            "target + projected",
            {
                "status": "save more",
                "projected": 6000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            monthly=100,
        )

    def test_06_svr(self):
        self.check_killed(
            "max(0, monthly",
            "max(1, monthly",
            {
                "status": "on track",
                "projected": 14390,
                "monthly_needed": 0.42,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(12000, 11990, 2),
            monthly=100,
        )

    def test_07_ror(self):
        self.check_killed(
            "projected >= target",
            "projected > target",
            {
                "status": "on track",
                "projected": 12000,
                "monthly_needed": 200,
                "years_needed": 5,
                "warning": "",
            },
            affordable=200,
        )

    def test_08_ror(self):
        self.check_killed(
            "needed <= affordable",
            "needed < affordable",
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

    def test_09_ror(self):
        self.check_killed(
            "total < target",
            "total <= target",
            {
                "status": "extend deadline",
                "projected": 2400,
                "monthly_needed": 600,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(7200, 0, 1),
        )

    def test_10_ror(self):
        self.check_killed(
            "months < MAX_YEARS",
            "months <= MAX_YEARS",
            {
                "status": "unrealistic",
                "projected": 12000,
                "monthly_needed": 3005,
                "years_needed": None,
                "warning": "",
            },
            goal=goal(180300, 0, 5),
        )

    def test_11_cor(self):
        self.check_killed(
            "total < target and",
            "total < target or",
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 400,
                "years_needed": 7,
                "warning": "",
            },
            goal=goal(24000, 0, 5),
        )

    def test_12_svr(self):
        self.check_killed(
            "growth + affordable",
            "growth + monthly",
            {
                "status": "extend deadline",
                "projected": 12000,
                "monthly_needed": 400,
                "years_needed": 7,
                "warning": "",
            },
            goal=goal(24000, 0, 5),
        )

    def test_13_ror(self):
        self.check_killed(
            "total >= target",
            "total > target",
            {
                "status": "extend deadline",
                "projected": 9600,
                "monthly_needed": 375,
                "years_needed": 5,
                "warning": "",
            },
            goal=goal(18000, 0, 4),
        )

    def test_14_ror(self):
        self.check_killed(
            "< MIN_INVESTING_YEARS",
            "<= MIN_INVESTING_YEARS",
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

    def test_15_cor(self):
        self.check_killed(
            "YEARS and rate",
            "YEARS or rate",
            {
                "status": "on track",
                "projected": 4800,
                "monthly_needed": 200,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(4800, 0, 2),
        )

    def test_16_ror(self):
        self.check_killed(
            "and rate > 0",
            "and rate >= 0",
            {
                "status": "on track",
                "projected": 4800,
                "monthly_needed": 200,
                "years_needed": 2,
                "warning": "",
            },
            goal=goal(4800, 0, 2),
        )


if __name__ == "__main__":
    unittest.main()
