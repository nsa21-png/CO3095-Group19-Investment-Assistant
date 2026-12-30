"""RHEMA-06 update_profile: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileConditions(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    def test_01_not_a_dictionary_true(self):
        self.check_error("at least one change", changes=5)

    def test_02_dictionary_but_empty(self):
        self.check_error("at least one change", changes={})

    def test_03_both_false(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            }
        )

    def test_04_money_field_true(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1600, 5000, "beginner"
                ),
                "changed": ["monthly_expenses"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"monthly_expenses": 1600},
        )

    def test_05_money_field_false_and_experience_true(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 5000, "advanced"
                ),
                "changed": ["experience"],
                "check_capacity": False,
                "check_risk": True,
            },
            changes={"experience": "advanced"},
        )

    def test_06_money_field_false_and_experience_false(self):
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


if __name__ == "__main__":
    unittest.main()
