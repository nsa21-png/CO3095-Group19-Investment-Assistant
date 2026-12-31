"""RHEMA-04 final_risk_profile: loop testing.

The validation loop always has two values, so it runs once or twice.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileLoops(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    def test_01_stops_in_first_iteration(self):
        self.check_error("Tolerance", tolerance="wrong")

    def test_02_stops_in_second_iteration(self):
        self.check_error("Capacity", capacity="wrong")

    def test_03_first_bad_value_is_reported(self):
        self.check_error("Tolerance", tolerance="wrong", capacity="wrong")

    def test_04_runs_both_times(self):
        self.check({"level": "high", "limited_by": "both"})


if __name__ == "__main__":
    unittest.main()
