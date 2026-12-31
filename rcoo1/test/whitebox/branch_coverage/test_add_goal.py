"""RHEMA-07 add_goal: branch coverage.

Together these inputs run every branch, true and false,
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


class AddGoalBranches(FunctionTestCase):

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

    # Condition: type(target) not in (int, float)
    def test_05_target_is_text(self):
        self.check_error("Target must be a number", target="100")

    # Condition: type(saved) not in (int, float)
    def test_06_saved_is_text(self):
        self.check_error("Amount saved must be a number", saved="100")

    # Condition: target == 0
    def test_07_target_is_zero(self):
        self.check_error("Target must be above zero", target=0)

    # Condition: saved >= target
    def test_08_target_already_reached(self):
        self.check_error("already reached", saved=20000)

    # Condition: type(years) is not int
    def test_09_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Condition: priority not in ("high", "medium", "low")
    def test_10_unknown_priority(self):
        self.check_error("Priority must be", priority="urgent")

    # Condition: the new goal has a higher priority
    def test_11_more_important_than_the_other_goal(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    # Condition: same priority, and the new goal is not sooner
    def test_12_same_priority_and_later(self):
        self.check(
            {"goals": [goal("Trip", 1, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 1, "medium")],
        )


if __name__ == "__main__":
    unittest.main()
