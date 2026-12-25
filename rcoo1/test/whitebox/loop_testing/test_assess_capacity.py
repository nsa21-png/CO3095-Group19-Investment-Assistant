"""RHEMA-03 assess_capacity: loop testing.

The validation loop always has four values, so it runs one to four times.

Tool: unittest.
"""

import unittest

from investment_assistant.loss_capacity import assess_capacity
from rcoo1.test.function_checks import FunctionTestCase


class AssessCapacityLoops(FunctionTestCase):

    function = staticmethod(assess_capacity)
    seed = {
        "annual_income": 36000,
        "monthly_expenses": 2000,
        "savings": 12000,
        "debt": 0,
        "years": 10,
    }

    def test_01_stops_in_first_iteration(self):
        self.check_error("Annual income", annual_income=-1)

    def test_02_stops_in_second_iteration(self):
        self.check_error("Monthly expenses", monthly_expenses=-1)

    def test_03_stops_in_third_iteration(self):
        self.check_error("Savings", savings=-1)

    def test_04_stops_in_last_iteration(self):
        self.check_error("Debt", debt=-1)

    def test_05_runs_all_four_times(self):
        self.check({"level": "high", "points": 8, "months_covered": 6.0})

    def test_06_first_bad_value_is_reported(self):
        self.check_error("Monthly expenses", monthly_expenses=-1, debt=-1)


if __name__ == "__main__":
    unittest.main()
