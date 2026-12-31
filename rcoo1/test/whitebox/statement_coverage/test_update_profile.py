"""RHEMA-06 update_profile: statement coverage.

Together these inputs run every statement
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileStatements(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    # Condition: not isinstance(profile, InvestorProfile)
    def test_01_no_profile(self):
        self.check_error("Create an investor profile", profile=None)

    # Condition: not isinstance(changes, dict)
    def test_02_changes_not_a_dictionary(self):
        self.check_error("at least one change", changes=["savings"])

    # Condition: any(field not in asdict(profile) for field in changes)
    def test_03_unknown_detail(self):
        self.check_error(
            "Unknown profile detail: email", changes={"email": "a@b.c"}
        )

    # Condition: money and experience changed
    def test_04_money_and_experience_change(self):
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

    # Condition: nothing changed
    def test_05_nothing_changes(self):
        self.check_error("same as before", changes={"savings": 5000})


if __name__ == "__main__":
    unittest.main()
