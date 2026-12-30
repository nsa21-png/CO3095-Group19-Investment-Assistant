"""RHEMA-05 create_pin: equivalence partitioning.

Each test takes one value from a valid or invalid partition. The other
inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinPartitions(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    def test_01_seed_input(self):
        self.check({"failed": 0, "locked_until": 0})

    def test_02_valid_four_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="1470", confirmation="1470"
        )

    def test_03_valid_six_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0},
            pin="192837",
            confirmation="192837",
        )

    def test_04_valid_starts_with_zero(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="0852", confirmation="0852"
        )

    def test_05_invalid_empty(self):
        self.check_error("only digits", pin="", confirmation="")

    def test_06_invalid_spaces(self):
        self.check_error("only digits", pin="25 80", confirmation="25 80")

    def test_07_invalid_none(self):
        self.check_error("only digits", pin=None, confirmation=None)

    def test_08_invalid_two_digits(self):
        self.check_error("4 to 8 digits", pin="25", confirmation="25")

    def test_09_invalid_twelve_digits(self):
        self.check_error(
            "4 to 8 digits", pin="258025802580", confirmation="258025802580"
        )

    def test_10_invalid_repeated_digit(self):
        self.check_error(
            "repeat one digit", pin="000000", confirmation="000000"
        )

    def test_11_invalid_rising_run(self):
        self.check_error("run of digits", pin="12345", confirmation="12345")

    def test_12_invalid_falling_run(self):
        self.check_error("run of digits", pin="98765", confirmation="98765")

    def test_13_invalid_confirmation(self):
        self.check_error("do not match", pin="1470", confirmation="0741")


if __name__ == "__main__":
    unittest.main()
