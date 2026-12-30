"""RHEMA-05 log_in: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInBranches(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    # Condition: not isinstance(pin, str)
    def test_01_pin_is_a_number(self):
        self.check_error("must be text", pin=2580)

    # Condition: now < record["locked_until"]
    def test_02_still_locked(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1001},
            },
            record={**RECORD, "failed": 3, "locked_until": 1001},
        )

    # Condition: record["locked_until"] == 0 and pin == "2580"
    def test_03_right_pin(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})

    # Condition: record["locked_until"] == 0 and record["failed"] + 1 >= 3 and
    # pin != "2580"
    def test_04_third_wrong_pin(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="0852",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    # Condition: 0 < record["locked_until"] <= now and pin != "2580"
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


if __name__ == "__main__":
    unittest.main()
