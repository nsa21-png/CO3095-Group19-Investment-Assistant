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

    # P6: a digit appears 3 times in a row
    def test_06_digit_three_times_in_a_row(self):
        self.check_error("3 times in a row", pin="2888", confirmation="2888")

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

    # L1: d1 == d2 and d2 == d3
    def test_11_loop_path_l1(self):
        self.check_error("3 times in a row", pin="5552", confirmation="5552")

    # L2: d1 == d2 and d2 != d3 and d3 == d4
    def test_12_loop_path_l2(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="5522", confirmation="5522"
        )

    # L3: d1 == d2 and d2 != d3 and d3 != d4
    def test_13_loop_path_l3(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="5528", confirmation="5528"
        )

    # L4: d1 != d2 and d2 == d3 and d3 == d4
    def test_14_loop_path_l4(self):
        self.check_error("3 times in a row", pin="2555", confirmation="2555")

    # L5: d1 != d2 and d2 == d3 and d3 != d4
    def test_15_loop_path_l5(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="2558", confirmation="2558"
        )

    # L6: d1 != d2 and d2 != d3 and d3 == d4
    def test_16_loop_path_l6(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="2855", confirmation="2855"
        )

    # L7: d1 != d2 and d2 != d3 and d3 != d4
    def test_17_loop_path_l7(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="2580", confirmation="2580"
        )


if __name__ == "__main__":
    unittest.main()
