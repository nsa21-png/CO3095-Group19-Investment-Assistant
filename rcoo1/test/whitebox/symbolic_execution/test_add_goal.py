"""RHEMA-07 add_goal: symbolic execution.

The tree and the conditions C1 to C17 and D1 to D4 are in
add_goal_tree.md. Each test uses one concrete input that satisfies its
path condition.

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


class AddGoalSymbolicPaths(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    # P1: len(goals) >= 10
    def test_01_ten_goals_already(self):
        self.check_error(
            "up to 10 goals", goals=[goal(str(n), 1, "low") for n in range(10)]
        )

    # P2: not isinstance(name, str)
    def test_02_name_is_a_number(self):
        self.check_error("name cannot be empty", name=5)

    # P3: not name.strip()
    def test_03_name_is_blank(self):
        self.check_error("name cannot be empty", name="   ")

    # P4: len(name.strip()) > 40
    def test_04_name_too_long(self):
        self.check_error("cannot exceed 40", name="A" * 41)

    # P5: the name is already used by another goal
    def test_05_name_already_used(self):
        self.check_error("already have a goal", name=" CAR ")

    # P6: type(target) not in (int, float)
    def test_06_target_is_text(self):
        self.check_error("Target must be a number", target="100")

    # P7: not math.isfinite(target)
    def test_07_target_is_infinite(self):
        self.check_error("Target must be a finite", target=float("inf"))

    # P8: target < 0
    def test_08_target_is_negative(self):
        self.check_error("Target cannot be negative", target=-1)

    # P9: type(saved) not in (int, float)
    def test_09_saved_is_text(self):
        self.check_error("Amount saved must be a number", saved="100")

    # P10: not math.isfinite(saved)
    def test_10_saved_is_infinite(self):
        self.check_error("Amount saved must be a finite", saved=float("inf"))

    # P11: saved < 0
    def test_11_saved_is_negative(self):
        self.check_error("Amount saved cannot be negative", saved=-1)

    # P12: target == 0
    def test_12_target_is_zero(self):
        self.check_error("Target must be above zero", target=0)

    # P13: saved >= target
    def test_13_target_already_reached(self):
        self.check_error("already reached", saved=20000)

    # P14: type(years) is not int
    def test_14_years_is_not_whole(self):
        self.check_error("Years must be a whole", years=5.5)

    # P15: years < 1
    def test_15_years_too_low(self):
        self.check_error("Years must be from 1 to 50", years=0)

    # P16: years > 50
    def test_16_years_too_high(self):
        self.check_error("Years must be from 1 to 50", years=51)

    # P17: priority not in ("high", "medium", "low")
    def test_17_unknown_priority(self):
        self.check_error("Priority must be", priority="urgent")

    # P18: valid, D1 true
    def test_18_first_goal(self):
        self.check({"goals": [HOUSE], "remaining": 15000}, goals=[])

    # P19: valid, D1 false, D2 true
    def test_19_more_important_than_the_other_goal(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    # P20: valid, D1 false, D2 false, D3 true, D4 true
    def test_20_same_priority_and_sooner(self):
        self.check(
            {"goals": [HOUSE, goal("Trip", 8, "medium")], "remaining": 15000},
            goals=[goal("Trip", 8, "medium")],
        )

    # P21: valid, D1 false, D2 false, D3 true, D4 false
    def test_21_same_priority_and_later(self):
        self.check(
            {"goals": [goal("Trip", 1, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 1, "medium")],
        )

    # P22: valid, D1 false, D2 false, D3 false
    def test_22_less_important_than_the_other_goal(self):
        self.check(
            {"goals": [goal("Rent", 9, "high"), HOUSE], "remaining": 15000},
            goals=[goal("Rent", 9, "high")],
        )


if __name__ == "__main__":
    unittest.main()
