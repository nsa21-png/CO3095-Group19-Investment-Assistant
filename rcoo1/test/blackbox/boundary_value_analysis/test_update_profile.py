"""RHEMA-06 update_profile: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileBoundaries(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    def test_01_amount_one_penny_lower(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 4999.99, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"savings": 4999.99},
        )

    def test_02_amount_the_same(self):
        self.check_error("same as before", changes={"savings": 5000})

    def test_03_amount_one_penny_higher(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 5000.01, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"savings": 5000.01},
        )

    def test_04_amount_zero(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 0, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"savings": 0},
        )

    def test_05_amount_below_zero(self):
        self.check_error(
            "Savings cannot be negative", changes={"savings": -0.01}
        )

    def test_06_age_seventeen(self):
        self.check_error("Age must be between", changes={"age": 17})

    def test_07_age_eighteen(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 18, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"age": 18},
        )

    def test_08_age_one_hundred_and_twenty(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 120, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"age": 120},
        )

    def test_09_age_one_hundred_and_twenty_one(self):
        self.check_error("Age must be between", changes={"age": 121})

    def test_10_name_of_50_characters(self):
        self.check(
            {
                "profile": create_profile(
                    "A" * 50, 30, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["name"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"name": "A" * 50},
        )

    def test_11_name_of_51_characters(self):
        self.check_error("cannot exceed 50", changes={"name": "A" * 51})

    def test_12_no_changes(self):
        self.check_error("at least one change", changes={})

    def test_13_one_change(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 31, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"age": 31},
        )

    def test_14_all_six_changes(self):
        self.check(
            {
                "profile": create_profile(
                    "Sam", 31, 60000, 2000, 9000, "advanced"
                ),
                "changed": [
                    "name",
                    "age",
                    "annual_income",
                    "monthly_expenses",
                    "savings",
                    "experience",
                ],
                "check_capacity": True,
                "check_risk": True,
            },
            changes={
                "name": "Sam",
                "age": 31,
                "annual_income": 60000,
                "monthly_expenses": 2000,
                "savings": 9000,
                "experience": "advanced",
            },
        )


if __name__ == "__main__":
    unittest.main()
