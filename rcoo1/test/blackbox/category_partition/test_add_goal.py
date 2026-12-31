"""RHEMA-07 add_goal: category partition.

The tests follow the frames in add_goal_frames.txt, which come from
the categories and choices in add_goal.tsl.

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


class AddGoalCategories(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    # Frame 1 <single>. Existing goals: None
    def test_01_existing_goals_none(self):
        self.check({"goals": [HOUSE], "remaining": 15000}, goals=[])

    # Frame 2 <error>. Existing goals: 10
    def test_02_existing_goals_10(self):
        self.check_error(
            "up to 10 goals", goals=[goal(str(n), 1, "low") for n in range(10)]
        )

    # Frame 3 <error>. Name: Already used
    def test_03_name_already_used(self):
        self.check_error("already have a goal", name="CAR")

    # Frame 4 <error>. Name: Blank
    def test_04_name_blank(self):
        self.check_error("name cannot be empty", name="")

    # Frame 5 <error>. Name: Over 40 characters
    def test_05_name_over_40_characters(self):
        self.check_error("cannot exceed 40", name="x" * 50)

    # Frame 6 <error>. Target: Zero
    def test_06_target_zero(self):
        self.check_error("above zero", target=0)

    # Frame 7 <error>. Target: Negative
    def test_07_target_negative(self):
        self.check_error("Target cannot", target=-10)

    # Frame 8 <error>. Target: Not a number
    def test_08_target_not_a_number(self):
        self.check_error("Target must be a number", target=None)

    # Frame 9 <single>. Saved: Zero
    def test_09_saved_zero(self):
        self.check({"remaining": 20000}, saved=0)

    # Frame 10 <error>. Saved: Target or more
    def test_10_saved_target_or_more(self):
        self.check_error("already reached", saved=25000)

    # Frame 11 <error>. Years: Outside 1 to 50
    def test_11_years_outside_1_to_50(self):
        self.check_error("Years must be from", years=70)

    # Frame 12 <error>. Years: Not whole
    def test_12_years_not_whole(self):
        self.check_error("Years must be a whole", years=2.5)

    # Frame 13 <single>. Priority: High
    def test_13_priority_high(self):
        self.check({"remaining": 15000}, priority="high")

    # Frame 14 <single>. Priority: Low
    def test_14_priority_low(self):
        self.check(
            {
                "goals": [goal("Car", 2, "low"), {**HOUSE, "priority": "low"}],
                "remaining": 15000,
            },
            priority="low",
        )

    # Frame 15 <error>. Priority: Unknown
    def test_15_priority_unknown(self):
        self.check_error("Priority must be", priority="HIGH")

    # Frame 16. First choice of every category
    def test_16_all_first_choices(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )


if __name__ == "__main__":
    unittest.main()
