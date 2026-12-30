"""RHEMA-05 log_in: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInPartitions(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    def test_01_seed_input(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    def test_02_right_pin(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    def test_03_right_pin_clears_failures(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    def test_04_wrong_pin(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1111",
        )

    def test_05_empty_pin_is_wrong(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="",
        )

    def test_06_locked_with_right_pin(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 5000},
            },
            record={**RECORD, "failed": 3, "locked_until": 5000},
        )

    def test_07_invalid_none(self):
        self.check_error("must be text", pin=None)

    def test_08_invalid_number(self):
        self.check_error("must be text", pin=2580)


if __name__ == "__main__":
    unittest.main()
