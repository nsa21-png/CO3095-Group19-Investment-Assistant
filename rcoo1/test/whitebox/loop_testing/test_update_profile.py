"""RHEMA-06 update_profile: loop testing.

The first loop runs once for each change. The second always runs six times,
once for each field, and skips the fields that are the same.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileLoops(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    def test_01_one_change_checked(self):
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

    def test_02_two_changes_checked(self):
        self.check(
            {
                "profile": create_profile(
                    "Sam", 31, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["name", "age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"name": "Sam", "age": 31},
        )

    def test_03_first_change_unknown(self):
        self.check_error(
            "Unknown profile detail: job", changes={"job": "chef", "age": 31}
        )

    def test_04_last_change_unknown(self):
        self.check_error(
            "Unknown profile detail: job", changes={"age": 31, "job": "chef"}
        )

    def test_05_no_changes_skips_the_loops(self):
        self.check_error("at least one change", changes={})

    def test_06_first_field_differs(self):
        self.check(
            {
                "profile": create_profile(
                    "Sam", 30, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["name"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"name": "Sam"},
        )

    def test_07_last_field_differs(self):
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

    def test_08_every_field_differs(self):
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

    def test_09_every_field_the_same(self):
        self.check_error("same as before", changes={"name": "Alex", "age": 30})


if __name__ == "__main__":
    unittest.main()
