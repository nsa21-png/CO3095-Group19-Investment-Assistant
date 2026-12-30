"""RHEMA-05 load_pin: concolic testing.

The first test runs the seed file. Each later file was found by negating one
constraint from that run. See load_pin_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import load_pin
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinConcolic(PinFileTestCase):

    # Seed run, path P5
    def test_01_good_record(self):
        self.check_loaded(RECORD)

    # Run 1 with C4 made true: path P4
    def test_02_part_missing(self):
        self.check_damaged({"salt": "ab"})

    # Run 1 with C3 made true: path P3
    def test_03_not_a_dictionary(self):
        self.check_damaged([])

    # Run 1 with C2 made true: path P2
    def test_04_not_json(self):
        self.check_damaged("not json")

    # Run 1 with C1 made true: path P1
    def test_05_no_file(self):
        self.assertIsNone(load_pin(self.path))


if __name__ == "__main__":
    unittest.main()
