"""RHEMA-04 final_risk_profile: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileBranches(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    # Condition: tolerance not in ("low", "medium", "high")
    def test_01_unknown_tolerance(self):
        self.check_error("Tolerance must be", tolerance="extreme")

    # Condition: experience not in ("beginner", "intermediate", "advanced")
    def test_02_unknown_experience(self):
        self.check_error("Invalid investment experience", experience="expert")

    # Condition: type(consistent) is not bool
    def test_03_consistent_is_text(self):
        self.check_error("Consistent must be", consistent="yes")

    # Condition: tolerance == "low" and capacity in ("medium", "high")
    def test_04_tolerance_is_lower(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"}, tolerance="low"
        )

    # Condition: capacity == "medium" and tolerance == "high"
    def test_05_capacity_is_lower(self):
        self.check(
            {"level": "medium", "limited_by": "capacity"}, capacity="medium"
        )

    # Condition: tolerance == capacity == "high" and experience == "beginner"
    def test_06_high_for_a_beginner(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    # Condition: tolerance == capacity == "high" and experience != "beginner"
    # and not consistent
    def test_07_high_with_inconsistent_answers(self):
        self.check(
            {"level": "medium", "limited_by": "answers"}, consistent=False
        )


if __name__ == "__main__":
    unittest.main()
