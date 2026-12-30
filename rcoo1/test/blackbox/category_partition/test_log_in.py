"""RHEMA-05 log_in: category partition.

The tests follow the frames in log_in_frames.txt, which come from
the categories and choices in log_in.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInCategories(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    # Frame 1 <single>. PIN: Wrong
    def test_01_pin_wrong(self):
        self.check(
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="9630",
        )

    # Frame 2 <error>. PIN: Not text
    def test_02_pin_not_text(self):
        self.check_error("must be text", pin=9630)

    # Frame 3 <single>. Earlier failures: Fewer than 3
    def test_03_earlier_failures_fewer_than_3(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 1, "locked_until": 0},
        )

    # Frame 4 <single>. Lock: Active
    def test_04_lock_active(self):
        self.check(
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 2000},
            },
            record={**RECORD, "failed": 3, "locked_until": 2000},
        )

    # Frame 5 <single>. Lock: Finished
    def test_05_lock_finished(self):
        self.check(
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 10},
        )

    # Frame 6. First choice of every category
    def test_06_all_first_choices(self):
        self.check({"status": "ok", "attempts_left": 3, "record": RECORD})


if __name__ == "__main__":
    unittest.main()
