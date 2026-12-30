"""RHEMA-05 create_pin: category partition.

The tests follow the frames in create_pin_frames.txt, which come from
the categories and choices in create_pin.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinCategories(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    # Frame 1 <error>. PIN type: Number
    def test_01_pin_type_number(self):
        self.check_error("only digits", pin=1470, confirmation=1470)

    # Frame 2 <error>. PIN type: Contains a letter
    def test_02_pin_type_contains_a_letter(self):
        self.check_error("only digits", pin="14b0", confirmation="14b0")

    # Frame 3 <error>. PIN type: Digits of another script
    def test_03_pin_type_digits_of_another_script(self):
        self.check_error("only digits", pin="१४७०", confirmation="१४७०")

    # Frame 4 <error>. PIN length: Under 4
    def test_04_pin_length_under_4(self):
        self.check_error("4 to 8 digits", pin="14", confirmation="14")

    # Frame 5 <error>. PIN length: Over 8
    def test_05_pin_length_over_8(self):
        self.check_error(
            "4 to 8 digits", pin="1470369258", confirmation="1470369258"
        )

    # Frame 6 <error>. PIN pattern: Digit 3 times in a row
    def test_06_pin_pattern_digit_3_times_in_a_row(self):
        self.check_error("3 times in a row", pin="5558", confirmation="5558")

    # Frame 7 <error>. PIN pattern: Rising run
    def test_07_pin_pattern_rising_run(self):
        self.check_error("run of digits", pin="2345", confirmation="2345")

    # Frame 8 <error>. PIN pattern: Falling run
    def test_08_pin_pattern_falling_run(self):
        self.check_error("run of digits", pin="5432", confirmation="5432")

    # Frame 9 <error>. Confirmation: Different
    def test_09_confirmation_different(self):
        self.check_error("do not match", pin="2580", confirmation="0852")

    # Frame 10. First choice of every category
    def test_10_all_first_choices(self):
        self.check({"failed": 0, "locked_until": 0})


if __name__ == "__main__":
    unittest.main()
