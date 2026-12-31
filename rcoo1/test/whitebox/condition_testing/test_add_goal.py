"""RHEMA-07 add_goal: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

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


class AddGoalConditions(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    def test_01_name_not_text(self):
        self.check_error("name cannot be empty", name=["House"])

    def test_02_name_text_but_blank(self):
        self.check_error("name cannot be empty", name="\t")

    def test_03_both_false(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    def test_04_years_low_bound_true(self):
        self.check_error("Years must be from", years=-1)

    def test_05_years_high_bound_true(self):
        self.check_error("Years must be from", years=99)


if __name__ == "__main__":
    unittest.main()
