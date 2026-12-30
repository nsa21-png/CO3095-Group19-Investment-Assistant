"""RHEMA-05 load_pin: category partition.

The tests follow the frames in load_pin_frames.txt, which come from the
categories and choices in load_pin.tsl.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import load_pin
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinCategories(PinFileTestCase):

    # Frame 1 <single>. File: Missing
    def test_01_file_missing(self):
        self.assertIsNone(load_pin(self.path))

    # Frame 2 <error>. Contents: Not JSON
    def test_02_contents_not_json(self):
        self.check_damaged("hello")

    # Frame 3 <error>. Contents: JSON but not a dictionary
    def test_03_contents_not_a_dictionary(self):
        self.check_damaged([1, 2])

    # Frame 4 <error>. Parts: One missing
    def test_04_parts_one_missing(self):
        self.check_damaged({"salt": "ab", "hash": "cd", "failed": 0})

    # Frame 5 <error>. Parts: One extra
    def test_05_parts_one_extra(self):
        self.check_damaged({**RECORD, "name": "Alex"})

    # Frame 6. First choice of every category
    def test_06_all_first_choices(self):
        self.check_loaded(RECORD)


if __name__ == "__main__":
    unittest.main()
