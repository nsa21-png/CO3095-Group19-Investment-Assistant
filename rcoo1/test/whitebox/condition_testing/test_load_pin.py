"""RHEMA-05 load_pin: condition testing.

A record is damaged if it is not a dictionary or its parts are wrong. Each
part of that condition is made true and false.

Tool: unittest.
"""

import unittest

from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinConditions(PinFileTestCase):

    def test_01_not_a_dictionary_true(self):
        self.check_damaged(5)

    def test_02_dictionary_but_parts_wrong(self):
        self.check_damaged({"salt": "ab"})

    def test_03_both_false(self):
        self.check_loaded(RECORD)


if __name__ == "__main__":
    unittest.main()
