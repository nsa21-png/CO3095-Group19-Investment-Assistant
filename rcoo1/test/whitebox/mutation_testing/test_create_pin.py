"""RHEMA-05 create_pin: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that an input tells the copy and the original apart.

ROR relational, COR conditional and AOR arithmetic operator replacement,
UOI unary operator insertion, SVR scalar variable replacement and
ABS absolute value insertion or removal.

Mutation score for these mutants = 10 killed / 10 = 100%.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinMutants(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    def test_01_ror(self):
        self.check_killed(
            "len(pin) < MIN_LENGTH",
            "len(pin) <= MIN_LENGTH",
            {"failed": 0, "locked_until": 0},
        )

    def test_02_ror(self):
        self.check_killed(
            "len(pin) > MAX_LENGTH",
            "len(pin) >= MAX_LENGTH",
            {"failed": 0, "locked_until": 0},
            pin="14703692",
            confirmation="14703692",
        )

    def test_03_cor(self):
        self.check_killed(
            "MIN_LENGTH or len",
            "MIN_LENGTH and len",
            "4 to 8 digits",
            pin="258",
            confirmation="258",
        )

    def test_04_ror(self):
        self.check_killed(
            "repeats > MAX_REPEATS",
            "repeats >= MAX_REPEATS",
            {"failed": 0, "locked_until": 0},
            pin="1122",
            confirmation="1122",
        )

    def test_05_cor(self):
        self.check_killed(
            "pin in DIGITS or",
            "pin in DIGITS and",
            "run of digits",
            pin="3456",
            confirmation="3456",
        )

    def test_06_ror(self):
        self.check_killed(
            "pin != confirmation",
            "pin == confirmation",
            {"failed": 0, "locked_until": 0},
        )

    def test_07_uoi(self):
        self.check_killed(
            "or not pin.isascii()",
            "or pin.isascii()",
            {"failed": 0, "locked_until": 0},
        )

    def test_08_svr(self):
        self.check_killed(
            '"failed": 0', '"failed": 1', {"failed": 0, "locked_until": 0}
        )

    def test_09_ror(self):
        self.check_killed(
            "digit == previous",
            "digit != previous",
            {"failed": 0, "locked_until": 0},
        )

    def test_10_aor(self):
        self.check_killed(
            "repeats + 1",
            "repeats - 1",
            "3 times in a row",
            pin="1112",
            confirmation="1112",
        )


if __name__ == "__main__":
    unittest.main()
