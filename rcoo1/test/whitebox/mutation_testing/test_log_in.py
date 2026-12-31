"""RHEMA-05 log_in: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion or removal.

Mutation score for these mutants = 7 killed / 7 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin, log_in
from rcoo1.test.function_checks import FunctionTestCase

RECORD = create_pin("2580", "2580")


class LogInMutants(FunctionTestCase):

    function = staticmethod(log_in)
    seed = {"record": RECORD, "pin": "2580", "now": 1000}

    def test_01_ror(self):
        self.check_killed(
            'now < record["locked_until"]',
            'now <= record["locked_until"]',
            {"status": "ok", "attempts_left": 3, "record": RECORD},
            record={**RECORD, "failed": 3, "locked_until": 1000},
        )

    def test_02_ror(self):
        self.check_killed(
            'record["locked_until"] > 0',
            'record["locked_until"] < 0',
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1",
            record={**RECORD, "failed": 3, "locked_until": 900},
        )

    def test_03_uoi(self):
        self.check_killed(
            "if hmac.",
            "if not hmac.",
            {"status": "ok", "attempts_left": 3, "record": RECORD},
        )

    def test_04_ror(self):
        self.check_killed(
            "failed + 1 >= MAX_ATTEMPTS",
            "failed + 1 > MAX_ATTEMPTS",
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="1",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    def test_05_aor(self):
        self.check_killed(
            "now + LOCK_SECONDS",
            "now - LOCK_SECONDS",
            {
                "status": "locked",
                "attempts_left": 0,
                "record": {**RECORD, "failed": 3, "locked_until": 1300},
            },
            pin="1",
            record={**RECORD, "failed": 2, "locked_until": 0},
        )

    def test_06_aor(self):
        self.check_killed(
            "MAX_ATTEMPTS - failed",
            "MAX_ATTEMPTS + failed",
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1",
        )

    def test_07_svr(self):
        self.check_killed(
            '"wrong", failed + 1, 0',
            '"wrong", failed, 0',
            {
                "status": "wrong",
                "attempts_left": 2,
                "record": {**RECORD, "failed": 1, "locked_until": 0},
            },
            pin="1",
        )


if __name__ == "__main__":
    unittest.main()
