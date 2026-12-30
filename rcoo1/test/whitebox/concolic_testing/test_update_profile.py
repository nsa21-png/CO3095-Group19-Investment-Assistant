"""RHEMA-06 update_profile: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See update_profile_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileConcolic(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    # Seed run, path P7
    def test_01_only_money_changes(self):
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

    # Run 1 with D2 made true: path P6
    def test_02_money_and_experience_change(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "advanced"
                ),
                "changed": ["savings", "experience"],
                "check_capacity": True,
                "check_risk": True,
            },
            changes={"savings": 6000, "experience": "advanced"},
        )

    # Run 1 with D1 made false: path P9
    def test_03_only_name_changes(self):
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

    # Run 3 with D2 made true: path P8
    def test_04_only_experience_changes(self):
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

    # Run 3 with D3 made false: path P10
    def test_05_nothing_changes(self):
        self.check_error("same as before", changes={"savings": 5000})

    # Run 1 with C5 made true: path P5
    def test_06_new_value_fails_profile_checks(self):
        self.check_error("Age must be between", changes={"age": 17})

    # Run 1 with C4 made true: path P4
    def test_07_unknown_detail(self):
        self.check_error(
            "Unknown profile detail: email", changes={"email": "a@b.c"}
        )

    # Run 1 with C3 made true: path P3
    def test_08_no_changes_given(self):
        self.check_error("at least one change", changes={})

    # Run 1 with C2 made true: path P2
    def test_09_changes_not_a_dictionary(self):
        self.check_error("at least one change", changes=["savings"])

    # Run 1 with C1 made true: path P1
    def test_10_no_profile(self):
        self.check_error("Create an investor profile", profile=None)


if __name__ == "__main__":
    unittest.main()
