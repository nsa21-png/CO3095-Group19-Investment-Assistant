"""RHEMA-05 load_pin: boundary value analysis.

A record needs exactly four parts, so the tests use three, four and five.

Tool: unittest.
"""

import unittest

from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinBoundaries(PinFileTestCase):

    def test_three_parts(self):
        self.check_damaged({key: RECORD[key] for key in list(RECORD)[:3]})

    def test_four_parts(self):
        self.check_loaded(RECORD)

    def test_five_parts(self):
        self.check_damaged({**RECORD, "extra": 1})


if __name__ == "__main__":
    unittest.main()
