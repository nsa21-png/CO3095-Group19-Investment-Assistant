"""RHEMA-05 create_pin: concolic testing.

The first test runs the seed input. Each later input was found by negating
one constraint from that run. See create_pin_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinConcolic(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    # Seed run, path P10
    def test_01_allowed_pin(self):
        self.check({"failed": 0, "locked_until": 0})

    # Run 1 with C9 made true: path P9
    def test_02_confirmation_differs(self):
        self.check_error("do not match", pin="2580", confirmation="2581")

    # Run 1 with C8 made true: path P8
    def test_03_falling_run(self):
        self.check_error("run of digits", pin="6543", confirmation="6543")

    # Run 1 with C7 made true: path P7
    def test_04_rising_run(self):
        self.check_error("run of digits", pin="3456", confirmation="3456")

    # Run 1 with C6 made true: path P6
    def test_05_digit_three_times_in_a_row(self):
        self.check_error("3 times in a row", pin="2888", confirmation="2888")

    # Run 1 with C5 made true: path P5
    def test_06_pin_too_long(self):
        self.check_error(
            "4 to 8 digits", pin="258025802", confirmation="258025802"
        )

    # Run 1 with C4 made true: path P4
    def test_07_pin_too_short(self):
        self.check_error("4 to 8 digits", pin="258", confirmation="258")

    # Run 1 with C3 made true: path P3
    def test_08_pin_has_a_letter(self):
        self.check_error("only digits", pin="25a0", confirmation="25a0")

    # Run 1 with C2 made true: path P2
    def test_09_pin_uses_other_digits(self):
        self.check_error("only digits", pin="٢٥٨٠", confirmation="٢٥٨٠")

    # Run 1 with C1 made true: path P1
    def test_10_pin_is_a_number(self):
        self.check_error("only digits", pin=2580, confirmation=2580)


if __name__ == "__main__":
    unittest.main()
