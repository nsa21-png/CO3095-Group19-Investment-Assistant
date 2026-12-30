"""RHEMA-05 log_in: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInBoundaries(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    def test_01_no_earlier_failures(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1",
        )

    def test_02_one_earlier_failure(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 1,
                "record": {**RECORD, "failed": 2, "locked_until": 0},
            },
            pin="1",
            record={**RECORD, "failed": 1, "locked_until": 0},
        )

    def test_03_two_earlier_failures(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="1",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    def test_04_one_second_before_unlock(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            record={**RECORD, "failed": 3, "locked_until": 1300},
            now=1299,
        )

    def test_05_exactly_at_unlock(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 1300},
            now=1300,
        )

    def test_06_one_second_after_unlock(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 1300},
            now=1301,
        )


if __name__ == "__main__":
    unittest.main()
