"""RHEMA-05 log_in: symbolic execution.

The tree and the conditions C1 to C1 and D1 to D4 are in
log_in_tree.md. Each test uses one concrete input that satisfies its
path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInSymbolicPaths(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    # P1: not isinstance(pin, str)
    def test_01_pin_is_a_number(self):
        self.check_error("must be text", pin=2580)

    # P2: valid, D1 true
    def test_02_still_locked(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1001},
            },
            record={**RECORD, "failed": 3, "locked_until": 1001},
        )

    # P3: valid, D1 false, D2 true, D3 true
    def test_03_right_pin_after_a_lock(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 900},
        )

    # P4: valid, D1 false, D2 true, D3 false
    def test_04_wrong_pin_after_a_lock(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="0852",
            record={**RECORD, "failed": 3, "locked_until": 900},
        )

    # P5: valid, D1 false, D2 false, D3 true
    def test_05_right_pin(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    # P6: valid, D1 false, D2 false, D3 false, D4 true
    def test_06_third_wrong_pin(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="0852",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    # P7: valid, D1 false, D2 false, D3 false, D4 false
    def test_07_first_wrong_pin(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="0852",
        )


if __name__ == "__main__":
    unittest.main()
