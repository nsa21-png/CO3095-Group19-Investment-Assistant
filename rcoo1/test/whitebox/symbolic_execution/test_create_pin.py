"""RHEMA-05 create_pin: symbolic execution.

The tree and the decisions C1 to C9 are in create_pin_tree.md. Each test
uses one concrete input that satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinSymbolicPaths(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    # P1: not isinstance(pin, str)
    def test_01_pin_is_a_number(self):
        self.check_error("only digits", pin=2580, confirmation=2580)

    # P2: not pin.isascii()
    def test_02_pin_uses_other_digits(self):
        self.check_error("only digits", pin="٢٥٨٠", confirmation="٢٥٨٠")

    # P3: not pin.isdigit()
    def test_03_pin_has_a_letter(self):
        self.check_error("only digits", pin="25a0", confirmation="25a0")

    # P4: len(pin) < 4
    def test_04_pin_too_short(self):
        self.check_error("4 to 8 digits", pin="258", confirmation="258")

    # P5: len(pin) > 8
    def test_05_pin_too_long(self):
        self.check_error(
            "4 to 8 digits", pin="258025802", confirmation="258025802"
        )

    # P6: len(set(pin)) == 1
    def test_06_one_repeated_digit(self):
        self.check_error("repeat one digit", pin="7777", confirmation="7777")

    # P7: pin in "0123456789"
    def test_07_rising_run(self):
        self.check_error("run of digits", pin="3456", confirmation="3456")

    # P8: pin in "9876543210"
    def test_08_falling_run(self):
        self.check_error("run of digits", pin="6543", confirmation="6543")

    # P9: pin != confirmation
    def test_09_confirmation_differs(self):
        self.check_error("do not match", pin="2580", confirmation="2581")

    # P10: all nine decisions false
    def test_10_allowed_pin(self):
        self.check({"failed": 0, "locked_until": 0})


if __name__ == "__main__":
    unittest.main()
