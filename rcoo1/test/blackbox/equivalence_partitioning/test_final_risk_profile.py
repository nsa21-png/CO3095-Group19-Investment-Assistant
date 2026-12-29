"""RHEMA-04 final_risk_profile: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfilePartitions(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    def test_01_seed_input(self):
        self.check({"level": "high", "limited_by": "both"})

    def test_02_valid_tolerance_limits(self):
        self.check(
            {"level": "medium", "limited_by": "tolerance"}, tolerance="medium"
        )

    def test_03_valid_capacity_limits(self):
        self.check({"level": "low", "limited_by": "capacity"}, capacity="low")

    def test_04_valid_both_low(self):
        self.check(
            {"level": "low", "limited_by": "both"},
            tolerance="low",
            capacity="low",
        )

    def test_05_valid_intermediate_high(self):
        self.check(
            {"level": "high", "limited_by": "both"}, experience="intermediate"
        )

    def test_06_valid_beginner_medium(self):
        self.check(
            {"level": "medium", "limited_by": "both"},
            tolerance="medium",
            capacity="medium",
            experience="beginner",
        )

    def test_07_invalid_tolerance_text(self):
        self.check_error("Tolerance must be", tolerance="HIGH")

    def test_08_invalid_tolerance_number(self):
        self.check_error("Tolerance must be", tolerance=3)

    def test_09_invalid_capacity_none(self):
        self.check_error("Capacity must be", capacity=None)

    def test_10_invalid_experience_empty(self):
        self.check_error("Invalid investment", experience="")

    def test_11_invalid_consistent_number(self):
        self.check_error("Consistent must be", consistent=1)


if __name__ == "__main__":
    unittest.main()
