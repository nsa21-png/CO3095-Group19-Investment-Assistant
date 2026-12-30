"""RHEMA-05 create_pin: condition testing.

Each part of a compound condition is made true and false. Names say which
part is being tested.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinConditions(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    def test_01_not_text(self):
        self.check_error("only digits", pin=1.5, confirmation=1.5)

    def test_02_text_but_not_ascii(self):
        self.check_error(
            "only digits", pin="２５８０", confirmation="２５８０"
        )

    def test_03_ascii_but_not_digits(self):
        self.check_error("only digits", pin="-258", confirmation="-258")

    def test_04_all_three_false(self):
        self.check({"failed": 0, "locked_until": 0})

    def test_05_too_short_true(self):
        self.check_error("4 to 8 digits", pin="1", confirmation="1")

    def test_06_too_long_true(self):
        self.check_error(
            "4 to 8 digits", pin="2580147036", confirmation="2580147036"
        )

    def test_07_rising_true(self):
        self.check_error("run of digits", pin="0123", confirmation="0123")

    def test_08_falling_true(self):
        self.check_error("run of digits", pin="3210", confirmation="3210")

    def test_09_neither_run(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="1324", confirmation="1324"
        )


if __name__ == "__main__":
    unittest.main()
