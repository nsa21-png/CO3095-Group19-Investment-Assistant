"""RHEMA-05 log_in: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInConditions(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    def test_01_locked_true(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1001},
            },
            record={**RECORD, "failed": 3, "locked_until": 1001},
        )

    def test_02_locked_false(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    def test_03_old_lock_true(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            record={**RECORD, "failed": 3, "locked_until": 1},
            pin="1",
        )

    def test_04_old_lock_false(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 1,
                "record": {**RECORD, "failed": 2, "locked_until": 0},
            },
            record={**RECORD, "failed": 1, "locked_until": 0},
            pin="1",
        )

    def test_05_limit_reached_true(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            record={**RECORD, "failed": 2, "locked_until": 0},
            pin="1",
        )

    def test_06_limit_reached_false(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1",
        )


if __name__ == "__main__":
    unittest.main()
