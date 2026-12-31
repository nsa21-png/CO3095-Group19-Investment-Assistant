"""RHEMA-07 add_goal: statement coverage.

Together these inputs run every statement
of the function at least once.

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


class AddGoalStatements(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    # Condition: len(goals) >= 10
    def test_01_ten_goals_already(self):
        self.check_error(
            "up to 10 goals", goals=[goal(str(n), 1, "low") for n in range(10)]
        )

    # Condition: not isinstance(name, str)
    def test_02_name_is_a_number(self):
        self.check_error("name cannot be empty", name=5)

    # Condition: len(name.strip()) > 40
    def test_03_name_too_long(self):
        self.check_error("cannot exceed 40", name="A" * 41)

    # Condition: the name is already used by another goal
    def test_04_name_already_used(self):
        self.check_error("already have a goal", name=" CAR ")

    # Condition: target == 0
    def test_05_target_is_zero(self):
        self.check_error("Target must be above zero", target=0)

    # Condition: saved >= target
    def test_06_target_already_reached(self):
        self.check_error("already reached", saved=20000)

    # Condition: priority not in ("high", "medium", "low")
    def test_07_unknown_priority(self):
        self.check_error("Priority must be", priority="urgent")

    # Condition: same priority, and the new goal is not sooner
    def test_08_same_priority_and_later(self):
        self.check(
            {"goals": [goal("Trip", 1, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 1, "medium")],
        )


if __name__ == "__main__":
    unittest.main()
