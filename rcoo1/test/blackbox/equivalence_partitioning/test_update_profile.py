"""RHEMA-06 update_profile: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfilePartitions(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    def test_01_seed_input(self):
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

    def test_02_valid_name(self):
        self.check(
            {
                "profile": create_profile(
                    "Jo", 30, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["name"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"name": "  Jo "},
        )

    def test_03_valid_age(self):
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

    def test_04_valid_income(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 45000, 1500, 5000, "beginner"
                ),
                "changed": ["annual_income"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"annual_income": 45000},
        )

    def test_05_valid_expenses(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 900, 5000, "beginner"
                ),
                "changed": ["monthly_expenses"],
                "check_capacity": True,
                "check_risk": False,
            },
            changes={"monthly_expenses": 900},
        )

    def test_06_valid_experience(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 5000, "advanced"
                ),
                "changed": ["experience"],
                "check_capacity": False,
                "check_risk": True,
            },
            changes={"experience": " Advanced "},
        )

    def test_07_valid_mix_of_details(self):
        self.check(
            {
                "profile": create_profile(
                    "Sam", 30, 30000, 1500, 9000, "advanced"
                ),
                "changed": ["name", "savings", "experience"],
                "check_capacity": True,
                "check_risk": True,
            },
            changes={"name": "Sam", "savings": 9000, "experience": "advanced"},
        )

    def test_08_invalid_profile(self):
        self.check_error("Create an investor profile", profile="Alex")

    def test_09_invalid_changes(self):
        self.check_error("at least one change", changes=None)

    def test_10_invalid_no_changes(self):
        self.check_error("at least one change", changes={})

    def test_11_invalid_field(self):
        self.check_error("Unknown profile detail", changes={"Savings": 1})

    def test_12_invalid_new_age(self):
        self.check_error("Age must be a whole number", changes={"age": "old"})

    def test_13_invalid_new_amount(self):
        self.check_error("Savings cannot be negative", changes={"savings": -5})

    def test_14_invalid_new_experience(self):
        self.check_error(
            "Invalid investment experience", changes={"experience": "expert"}
        )

    def test_15_invalid_same_amount(self):
        self.check_error("same as before", changes={"savings": 5000})

    def test_16_invalid_same_text(self):
        self.check_error(
            "same as before", changes={"experience": " Beginner "}
        )

    def test_original_profile_is_not_changed(self):
        profile = create_profile("Alex", 30, 30000, 1500, 5000, "beginner")
        update_profile(profile, {"savings": 6000})
        self.assertEqual(profile.savings, 5000)


if __name__ == "__main__":
    unittest.main()
