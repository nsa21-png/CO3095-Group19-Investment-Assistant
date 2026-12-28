"""RHEMA-04 final_risk_profile: symbolic execution.

The tree and the conditions C1 to C4 and D1 to D5 are in
final_risk_profile_tree.md. Each test uses one concrete input that
satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileSymbolicPaths(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    # P1: tolerance not in ("low", "medium", "high")
    def test_01_unknown_tolerance(self):
        self.check_error("Tolerance must be", tolerance="extreme")

    # P2: capacity not in ("low", "medium", "high")
    def test_02_unknown_capacity(self):
        self.check_error("Capacity must be", capacity="none")

    # P3: experience not in ("beginner", "intermediate", "advanced")
    def test_03_unknown_experience(self):
        self.check_error("Invalid investment experience", experience="expert")

    # P4: type(consistent) is not bool
    def test_04_consistent_is_text(self):
        self.check_error("Consistent must be", consistent="yes")

    # P5: valid, D1 true
    def test_05_tolerance_is_lower(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"}, tolerance="low"
        )

    # P6: valid, D1 false, D2 true
    def test_06_capacity_is_lower(self):
        self.check(
            {"level": "medium", "limited_by": "capacity"}, capacity="medium"
        )

    # P7: valid, D1 false, D2 false, D3 true, D4 true
    def test_07_high_for_a_beginner(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    # P8: valid, D1 false, D2 false, D3 true, D4 false, D5 true
    def test_08_high_with_inconsistent_answers(self):
        self.check(
            {"level": "medium", "limited_by": "answers"}, consistent=False
        )

    # P9: valid, D1 false, D2 false, D3 true, D4 false, D5 false
    def test_09_high_allowed(self):
        self.check({"level": "high", "limited_by": "both"})

    # P10: valid, D1 false, D2 false, D3 false
    def test_10_both_equal_and_not_high(self):
        self.check(
            {"level": "medium", "limited_by": "both"},
            tolerance="medium",
            capacity="medium",
        )


if __name__ == "__main__":
    unittest.main()
