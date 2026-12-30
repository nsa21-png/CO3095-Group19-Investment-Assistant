"""RHEMA-05 unlock: concolic testing.

The first test runs the seed input. Each later input was found by changing
one constraint from an earlier run. See unlock_trace.md.

Tool: unittest, with input and print replaced by unittest.mock.
"""

import unittest

from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class UnlockConcolic(PinFileTestCase):

    # Seed run, path P3
    def test_01_right_first_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("2580"), (True, 1))

    # Run 1 with I1 changed to locked: path P4
    def test_02_locked_first_time(self):
        self.write({**RECORD, "failed": 2})
        self.assertEqual(self.unlock("1"), (False, 1))

    # Run 1 with I1 changed to wrong: path P5
    def test_03_right_second_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2580"), (True, 2))

    # Run 3 with I2 changed to locked: path P6
    def test_04_locked_second_time(self):
        self.write({**RECORD, "failed": 1})
        self.assertEqual(self.unlock("1", "2"), (False, 2))

    # Run 3 with I2 changed to wrong: path P7
    def test_05_right_third_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2", "2580"), (True, 3))

    # Run 5 with I3 changed to locked: path P8
    def test_06_locked_third_time(self):
        self.write(RECORD)
        self.assertEqual(self.unlock("1", "2", "3"), (False, 3))

    # Run 1 with C2 changed to true: path P2
    def test_07_no_pin_set(self):
        self.assertEqual(self.unlock(), (True, 0))

    # Run 1 with C1 changed to true: path P1
    def test_08_damaged_file(self):
        self.write("damaged")
        self.assertEqual(self.unlock(), (False, 0))


if __name__ == "__main__":
    unittest.main()
