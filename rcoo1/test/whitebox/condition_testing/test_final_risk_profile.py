"""RHEMA-04 final_risk_profile: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileConditions(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    def test_01_high_and_beginner_both_true(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    def test_02_high_true_and_beginner_false(self):
        self.check({"level": "high", "limited_by": "both"})

    def test_03_high_false_and_beginner_true(self):
        self.check(
            {"level": "low", "limited_by": "both"},
            tolerance="low",
            capacity="low",
            experience="beginner",
        )

    def test_04_high_and_inconsistent_both_true(self):
        self.check(
            {"level": "medium", "limited_by": "answers"}, consistent=False
        )

    def test_05_high_false_and_inconsistent_true(self):
        self.check(
            {"level": "medium", "limited_by": "both"},
            tolerance="medium",
            capacity="medium",
            consistent=False,
        )

    def test_06_beginner_is_used_before_answers(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
            consistent=False,
        )


if __name__ == "__main__":
    unittest.main()
