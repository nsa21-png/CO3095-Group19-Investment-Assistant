"""RHEMA-07 add_goal: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.goals import add_goal, goal_order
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


class AddGoalPartitions(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    def test_01_seed_input(self):
        self.check(
            {"goals": [HOUSE, goal("Car", 2, "low")], "remaining": 15000}
        )

    def test_02_valid_after_higher_priority(self):
        self.check(
            {"goals": [goal("Rent", 9, "high"), HOUSE], "remaining": 15000},
            goals=[goal("Rent", 9, "high")],
        )

    def test_03_valid_same_priority_earlier_deadline(self):
        self.check(
            {"goals": [HOUSE, goal("Trip", 8, "medium")], "remaining": 15000},
            goals=[goal("Trip", 8, "medium")],
        )

    def test_04_valid_same_priority_later_deadline(self):
        self.check(
            {"goals": [goal("Trip", 1, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 1, "medium")],
        )

    def test_05_valid_name_is_trimmed(self):
        self.check(
            {"goals": [HOUSE], "remaining": 15000}, goals=[], name="  House  "
        )

    def test_06_valid_target_in_pence(self):
        self.check({"remaining": 99.98}, goals=[], target=99.99, saved=0.01)

    def test_07_invalid_name_none(self):
        self.check_error("name cannot be empty", name=None)

    def test_08_invalid_long_name(self):
        self.check_error("cannot exceed 40", name="B" * 80)

    def test_09_invalid_duplicate(self):
        self.check_error("already have a goal", name="car")

    def test_10_invalid_target_text(self):
        self.check_error("Target must be a number", target="20000")

    def test_11_invalid_saved_nan(self):
        self.check_error("Amount saved must be a finite", saved=float("nan"))

    def test_12_invalid_saved_above_target(self):
        self.check_error("already reached", saved=30000)

    def test_13_invalid_years_text(self):
        self.check_error("Years must be a whole", years="5")

    def test_14_invalid_priority_number(self):
        self.check_error("Priority must be", priority=1)

    def test_15_valid_same_priority_and_deadline_goes_last(self):
        self.check(
            {"goals": [goal("Trip", 5, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 5, "medium")],
        )

    def test_original_list_is_not_changed(self):
        goals = [goal("Car", 2, "low")]
        add_goal(goals, "House", 20000, 5000, 5, "medium")
        self.assertEqual(goals, [goal("Car", 2, "low")])

    def test_goal_order(self):
        """Priority matters most, then the deadline."""
        self.assertLess(
            goal_order(goal("A", 50, "high")),
            goal_order(goal("B", 1, "medium")),
        )
        self.assertLess(
            goal_order(goal("A", 1, "low")), goal_order(goal("B", 2, "low"))
        )


if __name__ == "__main__":
    unittest.main()
