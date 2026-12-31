"""RHEMA-04 final_risk_profile: boundary value analysis.

The levels are ordered low, medium, high, so the tests use every pair on
and next to the edge where the limiting value changes.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileBoundaries(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    def test_01_low_against_low(self):
        self.check(
            {"level": "low", "limited_by": "both"},
            tolerance="low",
            capacity="low",
        )

    def test_02_low_against_medium(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"},
            tolerance="low",
            capacity="medium",
        )

    def test_03_low_against_high(self):
        self.check(
            {"level": "low", "limited_by": "tolerance"},
            tolerance="low",
            capacity="high",
        )

    def test_04_medium_against_low(self):
        self.check(
            {"level": "low", "limited_by": "capacity"},
            tolerance="medium",
            capacity="low",
        )

    def test_05_medium_against_medium(self):
        self.check(
            {"level": "medium", "limited_by": "both"},
            tolerance="medium",
            capacity="medium",
        )

    def test_06_medium_against_high(self):
        self.check(
            {"level": "medium", "limited_by": "tolerance"},
            tolerance="medium",
            capacity="high",
        )

    def test_07_high_against_low(self):
        self.check(
            {"level": "low", "limited_by": "capacity"},
            tolerance="high",
            capacity="low",
        )

    def test_08_high_against_medium(self):
        self.check(
            {"level": "medium", "limited_by": "capacity"},
            tolerance="high",
            capacity="medium",
        )

    def test_09_high_against_high(self):
        self.check(
            {"level": "high", "limited_by": "both"},
            tolerance="high",
            capacity="high",
        )


if __name__ == "__main__":
    unittest.main()
