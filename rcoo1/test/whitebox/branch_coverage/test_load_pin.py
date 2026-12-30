"""RHEMA-05 load_pin: branch coverage.

Together these inputs run every branch, true and false, of the function at
least once.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import load_pin
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinBranches(PinFileTestCase):

    # File exists: false
    def test_01_no_file(self):
        self.assertIsNone(load_pin(self.path))

    # File exists: true. The text is JSON: false
    def test_02_not_json(self):
        self.check_damaged("not json")

    # The text is JSON: true. The record is damaged: true
    def test_03_not_a_dictionary(self):
        self.check_damaged([])

    # The record is damaged: true, by its parts
    def test_04_part_missing(self):
        self.check_damaged({"salt": "ab"})

    # The record is damaged: false
    def test_05_good_record(self):
        self.check_loaded(RECORD)


if __name__ == "__main__":
    unittest.main()
