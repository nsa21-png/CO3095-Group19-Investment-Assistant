"""RHEMA-06 update_profile: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational and COR conditional operator replacement, UOI unary
operator insertion and SVR scalar variable replacement.

Mutation score for these mutants = 9 killed / 9 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.profiles import create_profile
from investment_assistant.profile_updates import update_profile
from rcoo1.test.function_checks import FunctionTestCase


class UpdateProfileMutants(FunctionTestCase):

    function = staticmethod(update_profile)
    seed = {
        "profile": create_profile("Alex", 30, 30000, 1500, 5000, "beginner"),
        "changes": {"savings": 6000},
    }

    def test_01_ror(self):
        self.check_killed(
            "new[field] != old[field]",
            "new[field] == old[field]",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )

    def test_02_cor(self):
        self.check_killed(
            "dict) or not changes",
            "dict) and not changes",
            "at least one change",
            changes={},
        )

    def test_03_uoi(self):
        self.check_killed(
            "if field not in old",
            "if field in old",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )

    def test_04_uoi(self):
        self.check_killed(
            "if field in MONEY_FIELDS",
            "if field not in MONEY_FIELDS",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )

    def test_05_ror(self):
        self.check_killed(
            'field == "experience"',
            'field != "experience"',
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

    def test_06_svr(self):
        self.check_killed(
            "check_capacity = False",
            "check_capacity = True",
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

    def test_07_svr(self):
        self.check_killed(
            "check_risk = False",
            "check_risk = True",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )

    def test_08_uoi(self):
        self.check_killed(
            "if not changed",
            "if changed",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )

    def test_09_svr(self):
        self.check_killed(
            "details.update(changes)",
            "details.update(old)",
            {
                "profile": create_profile(
                    "Alex", 30, 30000, 1500, 6000, "beginner"
                ),
                "changed": ["savings"],
                "check_capacity": True,
                "check_risk": False,
            },
        )


if __name__ == "__main__":
    unittest.main()
