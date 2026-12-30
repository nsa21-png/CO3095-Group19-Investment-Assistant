"""RHEMA-05 load_pin: symbolic execution.

The tree and the decisions C1 to C4 are in load_pin_tree.md. Each test uses
one concrete file that satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import load_pin
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinSymbolicPaths(PinFileTestCase):

    # P1: C1
    def test_01_no_file(self):
        self.assertIsNone(load_pin(self.path))

    # P2: not C1, C2
    def test_02_not_json(self):
        self.check_damaged("not json")

    # P3: not C1, not C2, C3
    def test_03_not_a_dictionary(self):
        self.check_damaged([])

    # P4: not C1, not C2, not C3, C4
    def test_04_part_missing(self):
        self.check_damaged({"salt": "ab"})

    # P5: all four decisions false
    def test_05_good_record(self):
        self.check_loaded(RECORD)


if __name__ == "__main__":
    unittest.main()
