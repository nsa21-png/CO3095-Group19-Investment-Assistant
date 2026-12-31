"""RHEMA-06 update_profile: symbolic execution.

The tree, C1 to C5 and D1 to D3 are in update_profile_tree.md. Each test
uses one concrete input that satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileSymbolicPaths(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    # P1: C1
    def test_01_no_profile(self):
        self.check_error("Create an investor profile", profile=None)

    # P2: not C1, C2
    def test_02_changes_not_a_dictionary(self):
        self.check_error("at least one change", changes=["savings"])

    # P3: not C1 to C2, C3
    def test_03_no_changes_given(self):
        self.check_error("at least one change", changes={})

    # P4: not C1 to C3, C4
    def test_04_unknown_detail(self):
        self.check_error(
            "Unknown profile detail: email", changes={"email": "a@b.c"}
        )

    # P5: not C1 to C4, C5
    def test_05_new_value_fails_profile_checks(self):
        self.check_error("Age must be between", changes={"age": 17})

    # P6: valid, D1, D2
    def test_06_money_and_experience_change(self):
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

    # P7: valid, D1, not D2
    def test_07_only_money_changes(self):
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

    # P8: valid, not D1, D2
    def test_08_only_experience_changes(self):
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

    # P9: valid, not D1, not D2, D3
    def test_09_only_name_changes(self):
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

    # P10: valid, not D1, not D2, not D3
    def test_10_nothing_changes(self):
        self.check_error("same as before", changes={"savings": 5000})


if __name__ == "__main__":
    unittest.main()
