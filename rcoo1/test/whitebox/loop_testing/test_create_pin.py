"""RHEMA-05 create_pin: loop testing.

The loop compares each digit with the one before it, so it runs one time
fewer than the number of digits: three to seven times. It stops early when
a digit appears three times in a row.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import create_pin
from rcoo1.test.function_checks import FunctionTestCase


class CreatePinLoops(FunctionTestCase):

    function = staticmethod(create_pin)
    seed = {"pin": "2580", "confirmation": "2580"}

    def test_01_stops_in_second_iteration(self):
        self.check_error("3 times in a row", pin="5552", confirmation="5552")

    def test_02_stops_in_third_iteration(self):
        self.check_error("3 times in a row", pin="2555", confirmation="2555")

    def test_03_stops_in_last_of_seven_iterations(self):
        self.check_error(
            "3 times in a row", pin="25802555", confirmation="25802555"
        )

    def test_04_two_pairs_run_all_three_iterations(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="5522", confirmation="5522"
        )

    def test_05_pair_at_the_start_runs_to_the_end(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="5528", confirmation="5528"
        )

    def test_06_pair_at_the_end_runs_to_the_end(self):
        self.check(
            {"failed": 0, "locked_until": 0}, pin="2855", confirmation="2855"
        )

    def test_07_shortest_pin_runs_three_iterations(self):
        self.check({"failed": 0, "locked_until": 0})

    def test_08_longest_pin_runs_seven_iterations(self):
        self.check(
            {"failed": 0, "locked_until": 0},
            pin="25802580",
            confirmation="25802580",
        )

    def test_09_count_starts_again_after_a_pair(self):
        self.check(
            {"failed": 0, "locked_until": 0},
            pin="558855",
            confirmation="558855",
        )

    def test_10_loop_skipped_when_an_earlier_check_fails(self):
        self.check_error("only digits", pin="", confirmation="")


if __name__ == "__main__":
    unittest.main()
