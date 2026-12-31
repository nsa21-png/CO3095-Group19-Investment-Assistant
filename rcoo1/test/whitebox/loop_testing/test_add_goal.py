"""RHEMA-07 add_goal: loop testing.

Both loops run once for each existing goal, from zero to nine times. The
first looks for the same name and can stop early. The second counts the
goals that come before the new one.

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


class AddGoalLoops(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    def test_01_no_existing_goals(self):
        self.check({"goals": [HOUSE], "remaining": 15000}, goals=[])

    def test_02_one_existing_goal(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    def test_03_nine_existing_goals(self):
        self.check(
            {"remaining": 15000},
            goals=[goal(str(n), 1, "high") for n in range(9)],
        )

    def test_04_duplicate_is_first(self):
        self.check_error(
            "already have a goal",
            goals=[goal("House", 2, "low"), goal("Trip", 1, "low")],
        )

    def test_05_duplicate_is_last(self):
        self.check_error(
            "already have a goal",
            goals=[goal("Trip", 1, "low"), goal("House", 2, "low")],
        )

    def test_06_two_existing_goals(self):
        self.check(
            {
                "goals": [
                    HOUSE,
                    goal("Trip", 1, "low"),
                    goal("Car", 2, "low"),
                ],
                "remaining": 15000,
            },
            goals=[goal("Trip", 1, "low"), goal("Car", 2, "low")],
        )

    def test_07_goes_in_the_middle_of_three(self):
        self.check(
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

    def test_08_goes_after_all_three(self):
        self.check(
            {
                "goals": [
                    goal("Rent", 1, "high"),
                    goal("Trip", 5, "medium"),
                    goal("Car", 2, "low"),
                    {**HOUSE, "priority": "low"},
                ],
                "remaining": 15000,
            },
            goals=[
                goal("Rent", 1, "high"),
                goal("Trip", 5, "medium"),
                goal("Car", 2, "low"),
            ],
            priority="low",
        )


if __name__ == "__main__":
    unittest.main()
