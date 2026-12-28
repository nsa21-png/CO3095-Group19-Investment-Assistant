"""RHEMA-04 final_risk_profile: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion or removal.

Mutation score for these mutants = 8 killed / 8 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.risk_profile import final_risk_profile
from rcoo1.test.function_checks import FunctionTestCase


class FinalRiskProfileMutants(FunctionTestCase):

    function = staticmethod(final_risk_profile)
    seed = {
        "tolerance": "high",
        "capacity": "high",
        "experience": "advanced",
        "consistent": True,
    }

    def test_01_ror(self):
        self.check_killed(
            "tolerance_rank < capacity_rank",
            "tolerance_rank <= capacity_rank",
            {"level": "low", "limited_by": "both"},
            tolerance="low",
            capacity="low",
        )

    def test_02_ror(self):
        self.check_killed(
            "capacity_rank < tolerance_rank",
            "capacity_rank > tolerance_rank",
            {"level": "low", "limited_by": "capacity"},
            capacity="low",
        )

    def test_03_svr(self):
        self.check_killed(
            'limited_by = capacity, "capacity"',
            'limited_by = tolerance, "capacity"',
            {"level": "low", "limited_by": "capacity"},
            capacity="low",
        )

    def test_04_cor(self):
        self.check_killed(
            'level == "high" and experience',
            'level == "high" or experience',
            {"level": "high", "limited_by": "both"},
        )

    def test_05_ror(self):
        self.check_killed(
            'experience == "beginner"',
            'experience != "beginner"',
            {"level": "medium", "limited_by": "experience"},
            experience="beginner",
        )

    def test_06_uoi(self):
        self.check_killed(
            "and not consistent",
            "and consistent",
            {"level": "medium", "limited_by": "answers"},
            consistent=False,
        )

    def test_07_uoi(self):
        self.check_killed(
            "if experience not in",
            "if experience in",
            "Invalid investment",
            experience="expert",
        )

    def test_08_uoi(self):
        self.check_killed(
            "if value not in",
            "if value in",
            "Tolerance must be",
            tolerance="extreme",
        )


if __name__ == "__main__":
    unittest.main()
