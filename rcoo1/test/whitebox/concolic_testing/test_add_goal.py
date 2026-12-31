"""RHEMA-07 add_goal: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See add_goal_trace.md.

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


class AddGoalConcolic(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    # Seed run, path P19
    def test_01_more_important_than_the_other_goal(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    # Run 1 with D2 made false: path P20
    def test_02_same_priority_and_sooner(self):
        self.check(
            {"goals": [HOUSE, goal("Trip", 8, "medium")], "remaining": 15000},
            goals=[goal("Trip", 8, "medium")],
        )

    # Run 2 with D4 made false: path P21
    def test_03_same_priority_and_later(self):
        self.check(
            {"goals": [goal("Trip", 1, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 1, "medium")],
        )

    # Run 2 with D3 made false: path P22
    def test_04_less_important_than_the_other_goal(self):
        self.check(
            {"goals": [goal("Rent", 9, "high"), HOUSE], "remaining": 15000},
            goals=[goal("Rent", 9, "high")],
        )

    # Run 1 with D1 made true: path P18
    def test_05_first_goal(self):
        self.check({"goals": [HOUSE], "remaining": 15000}, goals=[])

    # Run 1 with C17 made true: path P17
    def test_06_unknown_priority(self):
        self.check_error("Priority must be", priority="urgent")

    # Run 1 with C16 made true: path P16
    def test_07_years_too_high(self):
        self.check_error("Years must be from 1 to 50", years=51)

    # Run 1 with C15 made true: path P15
    def test_08_years_too_low(self):
        self.check_error("Years must be from 1 to 50", years=0)

    # Run 1 with C14 made true: path P14
    def test_09_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # Run 1 with C13 made true: path P13
    def test_10_target_already_reached(self):
        self.check_error("already reached", saved=20000)

    # Run 1 with C12 made true: path P12
    def test_11_target_is_zero(self):
        self.check_error("Target must be above zero", target=0)

    # Run 1 with C11 made true: path P11
    def test_12_saved_is_negative(self):
        self.check_error("Amount saved cannot be negative", saved=-1)

    # Run 1 with C10 made true: path P10
    def test_13_saved_is_infinite(self):
        self.check_error("Amount saved must be a finite", saved=float("inf"))

    # Run 1 with C9 made true: path P9
    def test_14_saved_is_text(self):
        self.check_error("Amount saved must be a number", saved="100")

    # Run 1 with C8 made true: path P8
    def test_15_target_is_negative(self):
        self.check_error("Target cannot be negative", target=-1)

    # Run 1 with C7 made true: path P7
    def test_16_target_is_infinite(self):
        self.check_error("Target must be a finite", target=float("inf"))

    # Run 1 with C6 made true: path P6
    def test_17_target_is_text(self):
        self.check_error("Target must be a number", target="100")

    # Run 1 with C5 made true: path P5
    def test_18_name_already_used(self):
        self.check_error("already have a goal", name=" CAR ")

    # Run 1 with C4 made true: path P4
    def test_19_name_too_long(self):
        self.check_error("cannot exceed 40", name="A" * 41)

    # Run 1 with C3 made true: path P3
    def test_20_name_is_blank(self):
        self.check_error("name cannot be empty", name="   ")

    # Run 1 with C2 made true: path P2
    def test_21_name_is_a_number(self):
        self.check_error("name cannot be empty", name=5)

    # Run 1 with C1 made true: path P1
    def test_22_ten_goals_already(self):
        self.check_error(
            "up to 10 goals", goals=[goal(str(n), 1, "low") for n in range(10)]
        )


if __name__ == "__main__":
    unittest.main()
