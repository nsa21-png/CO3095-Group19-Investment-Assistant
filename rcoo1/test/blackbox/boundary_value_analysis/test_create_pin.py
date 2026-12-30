"""RHEMA-05 create_pin: boundary value analysis.

Each limit is tested on, just below and just above the edge where that
is possible. The other inputs keep their valid seed values.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinBoundaries(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    def test_01_three_digits(self):
        self.check_error("4 to 8 digits", pin="147", confirmation="147")

    def test_02_four_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="1470", confirmation="1470"
        )

    def test_03_five_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="14703", confirmation="14703"
        )

    def test_04_seven_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0},
            pin="1470369",
            confirmation="1470369",
        )

    def test_05_eight_digits(self):
        self.check(
            {"failed": 0, "locked_until": 0},
            pin="14703692",
            confirmation="14703692",
        )

    def test_06_nine_digits(self):
        self.check_error(
            "4 to 8 digits", pin="147036925", confirmation="147036925"
        )

    def test_07_run_broken_at_the_end(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="1235", confirmation="1235"
        )

    def test_08_run_past_nine(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="7890", confirmation="7890"
        )

    def test_09_last_run_before_nine(self):
        self.check_error("run of digits", pin="6789", confirmation="6789")

    def test_10_digit_twice_in_a_row(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="1122", confirmation="1122"
        )

    def test_11_digit_three_times_in_a_row(self):
        self.check_error("3 times in a row", pin="1112", confirmation="1112")

    def test_12_digit_four_times_in_a_row(self):
        self.check_error("3 times in a row", pin="1111", confirmation="1111")


if __name__ == "__main__":
    unittest.main()
