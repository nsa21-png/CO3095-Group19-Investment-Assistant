"""RHEMA-07 add_goal: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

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


class AddGoalBoundaries(FunctionTestCase):

    function = staticmethod(add_goal)
    seed = {
        "goals": [goal("Car", 2, "low")],
        "name": "House",
        "target": 20000,
        "saved": 5000,
        "years": 5,
        "priority": "medium",
    }

    def test_01_nine_goals_already(self):
        self.check(
            {"remaining": 15000},
            goals=[goal(str(n), 1, "high") for n in range(9)],
        )

    def test_02_ten_goals_already(self):
        self.check_error(
            "up to 10 goals",
            goals=[goal(str(n), 1, "high") for n in range(10)],
        )

    def test_03_name_of_one(self):
        self.check({"remaining": 15000}, name="A")

    def test_04_name_of_40(self):
        self.check({"remaining": 15000}, name="A" * 40)

    def test_05_name_of_41(self):
        self.check_error("cannot exceed 40", name="A" * 41)

    def test_06_target_zero(self):
        self.check_error("above zero", target=0, saved=0)

    def test_07_smallest_target(self):
        self.check({"remaining": 0.01}, target=0.01, saved=0)

    def test_08_saved_zero(self):
        self.check({"remaining": 20000}, saved=0)

    def test_09_saved_below_zero(self):
        self.check_error("Amount saved cannot", saved=-0.01)

    def test_10_saved_just_below_target(self):
        self.check({"remaining": 0.01}, saved=19999.99)

    def test_11_saved_equal_to_target(self):
        self.check_error("already reached", saved=20000)

    def test_12_years_zero(self):
        self.check_error("Years must be from", years=0)

    def test_13_years_one(self):
        self.check({"remaining": 15000}, years=1)

    def test_14_years_fifty(self):
        self.check({"remaining": 15000}, years=50)

    def test_15_years_fifty_one(self):
        self.check_error("Years must be from", years=51)

    def test_16_deadline_one_year_sooner(self):
        self.check(
            {"goals": [HOUSE, goal("Trip", 6, "medium")], "remaining": 15000},
            goals=[goal("Trip", 6, "medium")],
        )

    def test_17_deadline_the_same(self):
        self.check(
            {"goals": [goal("Trip", 5, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 5, "medium")],
        )

    def test_18_deadline_one_year_later(self):
        self.check(
            {"goals": [goal("Trip", 4, "medium"), HOUSE], "remaining": 15000},
            goals=[goal("Trip", 4, "medium")],
        )


if __name__ == "__main__":
    unittest.main()
