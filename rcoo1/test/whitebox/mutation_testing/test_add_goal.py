"""RHEMA-07 add_goal: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational and AOR arithmetic operator replacement, UOI unary operator
insertion and SVR scalar variable replacement.

Mutation score for these mutants = 10 killed / 10 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.goals import add_goal
from rcoo1.test.function_checks import FunctionTestCase


def goal(name, years, priority):
    """Return an existing goal."""
    return {
        "name": name,
        "target": 1000,
        "saved": 0,
        "years": years,
        "priority": priority,
    }


HOUSE = {
    "name": "House",
    "target": 20000,
    "saved": 5000,
    "years": 5,
    "priority": "medium",
}


class AddGoalMutants(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    def test_01_ror(self):
        self.check_killed(
            "len(goals) >= MAX_GOALS",
            "len(goals) > MAX_GOALS",
            "up to 10 goals",
            goals=[goal(str(n), 1, "low") for n in range(10)],
        )

    def test_02_ror(self):
        self.check_killed(
            "len(name) > MAX_NAME_LENGTH",
            "len(name) >= MAX_NAME_LENGTH",
            {"remaining": 15000},
            name="A" * 40,
        )

    def test_03_ror(self):
        self.check_killed(
            "target == 0", "target == 1", {"remaining": 1}, target=1, saved=0
        )

    def test_04_ror(self):
        self.check_killed(
            "saved >= target", "saved > target", "already reached", saved=20000
        )

    def test_05_aor(self):
        self.check_killed(
            "target - saved", "target + saved", {"remaining": 15000}
        )

    def test_06_svr(self):
        self.check_killed(
            "years, 1, MAX", "years, 0, MAX", "Years must be from", years=0
        )

    def test_07_uoi(self):
        self.check_killed(
            "or not name.strip()", "or name.strip()", {"remaining": 15000}
        )

    def test_08_ror(self):
        self.check_killed(
            "name.lower():", "name:", "already have a goal", name="CAR"
        )

    def test_09_ror(self):
        self.check_killed(
            "goal_order(goal) <=",
            "goal_order(goal) <",
            {"goals": [goal("Trip", 5, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 5, "medium")],
        )

    def test_10_aor(self):
        self.check_killed(
            "position += 1",
            "position -= 1",
            {
                "goals": [
                    goal("Rent", 1, "high"),
                    goal("Trip", 5, "medium"),
                    HOUSE,
                    goal("Car", 2, "low"),
                ],
                "remaining": 15000,
            },
            goals=[
                goal("Rent", 1, "high"),
                goal("Trip", 5, "medium"),
                goal("Car", 2, "low"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
