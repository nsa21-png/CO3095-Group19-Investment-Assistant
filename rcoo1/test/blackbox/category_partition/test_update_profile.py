"""RHEMA-06 update_profile: category partition.

The tests follow the frames in update_profile_frames.txt, which come from
the categories and choices in update_profile.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileCategories(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    # Frame 1 <error>. Profile: Missing
    def test_01_profile_missing(self):
        self.check_error("Create an investor profile", profile=None)

    # Frame 2 <single>. Changes: Several details
    def test_02_changes_several_details(self):
        self.check(
            {
                "profile": create_profile(
                    "Sam", 50, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["name", "age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"name": "Sam", "age": 50},
        )

    # Frame 3 <error>. Changes: None given
    def test_03_changes_none_given(self):
        self.check_error("at least one change", changes={})

    # Frame 4 <error>. Changes: Unknown detail
    def test_04_changes_unknown_detail(self):
        self.check_error("Unknown profile detail", changes={"job": "nurse"})

    # Frame 5 <single>. Detail: Experience
    def test_05_detail_experience(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 5000, "intermediate"
                ),
                "changed": ["experience"],
                "check_capacity": False,
                "check_risk": True,
            },
            changes={"experience": "intermediate"},
        )

    # Frame 6 <single>. Detail: Name or age
    def test_06_detail_name_or_age(self):
        self.check(
            {
                "profile": create_profile(
                    "Alex", 65, 30000, 1500, 5000, "beginner"
                ),
                "changed": ["age"],
                "check_capacity": False,
                "check_risk": False,
            },
            changes={"age": 65},
        )

    # Frame 7 <error>. New value: Same as before
    def test_07_new_value_same_as_before(self):
        self.check_error("same as before", changes={"savings": 5000})

    # Frame 8 <error>. New value: Not allowed
    def test_08_new_value_not_allowed(self):
        self.check_error(
            "Savings must be a number", changes={"savings": "lots"}
        )

    # Frame 9. First choice of every category
    def test_09_all_first_choices(self):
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


if __name__ == "__main__":
    unittest.main()
