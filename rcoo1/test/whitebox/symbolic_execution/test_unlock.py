"""RHEMA-05 unlock: symbolic execution.

The tree and the decisions are in unlock_tree.md. Each test uses one saved
file and typed PINs that satisfy its path condition, then checks the result
and how many PINs were asked for.

Tool: unittest, with input and print replaced by unittest.mock.
"""

import unittest

from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class UnlockSymbolicPaths(PinFileTestCase):

    # P1: C1
    def test_01_damaged_file(self):
        self.write("damaged")
        self.assertEqual(self.unlock(), (False, 0))

    # P2: not C1, C2
    def test_02_no_pin_set(self):
        self.assertEqual(self.unlock(), (True, 0))

    # P3: valid, I1 ok
    def test_03_right_first_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("2580"), (True, 1))

    # P4: valid, I1 locked
    def test_04_locked_first_time(self):
        self.write({**RECORD, "failed": 2})
        self.assertEqual(self.unlock("1"), (False, 1))

    # P5: valid, I1 wrong, I2 ok
    def test_05_right_second_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2580"), (True, 2))

    # P6: valid, I1 wrong, I2 locked
    def test_06_locked_second_time(self):
        self.write({**RECORD, "failed": 1})
        self.assertEqual(self.unlock("1", "2"), (False, 2))

    # P7: valid, I1 wrong, I2 wrong, I3 ok
    def test_07_right_third_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2", "2580"), (True, 3))

    # P8: valid, I1 wrong, I2 wrong, I3 locked
    def test_08_locked_third_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2", "3"), (False, 3))


if __name__ == "__main__":
    unittest.main()
