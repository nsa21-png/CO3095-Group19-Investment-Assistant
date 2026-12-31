"""RHEMA-04 final_risk_profile: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See final_risk_profile_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileConcolic(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    # Seed run, path P9
    def test_01_high_allowed(self):
        self.check({"level": "high", "limited_by": "both"})

    # Run 1 with D5 made true: path P8
    def test_02_high_with_inconsistent_answers(self):
        self.check(
            {"level": "medium", "limited_by": "answers"}, consistent=False
        )

    # Run 1 with D4 made true: path P7
    def test_03_high_for_a_beginner(self):
        self.check(
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    # Run 1 with D3 made false: path P10
    def test_04_both_equal_and_not_high(self):
        self.check(
            {"level": "medium", "limited_by": "both"},
            tolerance="medium",
            capacity="medium",
        )

    # Run 1 with D2 made true: path P6
    def test_05_capacity_is_lower(self):
        self.check(
            {"level": "medium", "limited_by": "capacity"}, capacity="medium"
        )

    # Run 1 with D1 made true: path P5
    def test_06_tolerance_is_lower(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"}, tolerance="low"
        )

    # Run 1 with C4 made true: path P4
    def test_07_consistent_is_text(self):
        self.check_error("Consistent must be", consistent="yes")

    # Run 1 with C3 made true: path P3
    def test_08_unknown_experience(self):
        self.check_error("Invalid investment experience", experience="expert")

    # Run 1 with C2 made true: path P2
    def test_09_unknown_capacity(self):
        self.check_error("Capacity must be", capacity="none")

    # Run 1 with C1 made true: path P1
    def test_10_unknown_tolerance(self):
        self.check_error("Tolerance must be", tolerance="extreme")


if __name__ == "__main__":
    unittest.main()
