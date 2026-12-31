"""RHEMA-03 assess_capacity: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion or removal.

Mutation score for these mutants = 9 killed / 9 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityMutants(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    def test_01_ror(self):
        self.check_killed(
            "months >= GOOD_MONTHS_COVERED",
            "months > GOOD_MONTHS_COVERED",
            {"level": "high", "points": 8, "months_covered": 6.0},
        )

    def test_02_ror(self):
        self.check_killed(
            "months >= MIN_MONTHS_COVERED",
            "months > MIN_MONTHS_COVERED",
            {"level": "high", "points": 7, "months_covered": 3.0},
            savings=6000,
        )

    def test_03_aor(self):
        self.check_killed(
            "monthly_income - monthly_expenses",
            "monthly_income + monthly_expenses",
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=12000,
        )

    def test_04_ror(self):
        self.check_killed(
            "spare > 0",
            "spare >= 0",
            {"level": "medium", "points": 6, "months_covered": 6.0},
            monthly_expenses=3000,
            savings=18000,
        )

    def test_05_ror(self):
        self.check_killed(
            "debt <= savings",
            "debt < savings",
            {"level": "high", "points": 7, "months_covered": 6.0},
            debt=12000,
        )

    def test_06_ror(self):
        self.check_killed(
            "years >= LONG_INVESTING_YEARS",
            "years > LONG_INVESTING_YEARS",
            {"level": "high", "points": 8, "months_covered": 6.0},
        )

    def test_07_cor(self):
        self.check_killed(
            "spare < 0 or",
            "spare < 0 and",
            {"level": "low", "points": 6, "months_covered": 6.0},
            annual_income=12000,
        )

    def test_08_ror(self):
        self.check_killed(
            "points < MIN_MEDIUM_POINTS",
            "points <= MIN_MEDIUM_POINTS",
            {"level": "medium", "points": 4, "months_covered": 3.0},
            monthly_expenses=3000,
            savings=9000,
            years=5,
        )

    def test_09_ror(self):
        self.check_killed(
            "points < MIN_HIGH_POINTS",
            "points <= MIN_HIGH_POINTS",
            {"level": "high", "points": 7, "months_covered": 6.0},
            years=5,
        )


if __name__ == "__main__":
    unittest.main()
