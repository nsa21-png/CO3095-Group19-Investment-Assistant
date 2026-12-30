"""RHEMA-05 log_in: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from an earlier run. See log_in_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInConcolic(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    # Seed run, path P5
    def test_01_right_pin(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    # Run 1 with D3 made false: path P6
    def test_02_third_wrong_pin(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="0852",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    # Run 2 with D4 made false: path P7
    def test_03_first_wrong_pin(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="0852",
        )

    # Run 1 with D2 made true: path P3
    def test_04_right_pin_after_a_lock(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 900},
        )

    # Run 4 with D3 made false: path P4
    def test_05_wrong_pin_after_a_lock(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="0852",
            record={**RECORD, "failed": 3, "locked_until": 900},
        )

    # Run 1 with D1 made true: path P2
    def test_06_still_locked(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1001},
            },
            record={**RECORD, "failed": 3, "locked_until": 1001},
        )

    # Run 1 with C1 made true: path P1
    def test_07_pin_is_a_number(self):
        self.check_error("must be text", pin=2580)


if __name__ == "__main__":
    unittest.main()
