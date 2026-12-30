"""RHEMA-05 create_pin: branch coverage.

Together these inputs run every branch, true and false,
of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinBranches(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    # Condition: not isinstance(pin, str)
    def test_01_pin_is_a_number(self):
        self.check_error("only digits", pin=2580, confirmation=2580)

    # Condition: not pin.isdigit()
    def test_02_pin_has_a_letter(self):
        self.check_error("only digits", pin="25a0", confirmation="25a0")

    # Condition: len(pin) < 4
    def test_03_pin_too_short(self):
        self.check_error("4 to 8 digits", pin="258", confirmation="258")

    # Condition: any(a == b == c for a, b, c in zip(pin, pin[1:], pin[2:]))
    def test_04_digit_three_times_in_a_row(self):
        self.check_error("3 times in a row", pin="2888", confirmation="2888")

    # Condition: pin in "0123456789"
    def test_05_rising_run(self):
        self.check_error("run of digits", pin="3456", confirmation="3456")

    # Condition: pin != confirmation
    def test_06_confirmation_differs(self):
        self.check_error("do not match", pin="2580", confirmation="2581")

    # Condition: pin == confirmation
    def test_07_allowed_pin(self):
        self.check({"failed": 0, "locked_until": 0})


if __name__ == "__main__":
    unittest.main()
