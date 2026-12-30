"""RHEMA-03 check_amount and check_whole: symbolic execution.

The trees and conditions are in validation_tree.md. Each test uses one
concrete input that satisfies its path condition.

Tool: unittest.
"""

import unittest

from investment_assistant.validation import check_amount, check_whole


class ValidationSymbolicPaths(unittest.TestCase):

    # A1: C1
    def test_01_amount_is_text(self):
        with self.assertRaisesRegex(ValueError, "must be a number"):
            check_amount("Cost", "5")

    # A2: not C1, C2
    def test_02_amount_is_infinite(self):
        with self.assertRaisesRegex(ValueError, "must be a finite"):
            check_amount("Cost", float("inf"))

    # A3: not C1, not C2, C3
    def test_03_amount_is_negative(self):
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            check_amount("Cost", -1)

    # A4: not C1, not C2, not C3
    def test_04_amount_is_allowed(self):
        self.assertIsNone(check_amount("Cost", 5))

    # W1: C1
    def test_05_whole_number_is_a_decimal(self):
        with self.assertRaisesRegex(ValueError, "must be a whole"):
            check_whole("Years", 5.5, 1, 10)

    # W2: not C1, C2
    def test_06_whole_number_is_too_low(self):
        with self.assertRaisesRegex(ValueError, "must be from 1 to 10"):
            check_whole("Years", 0, 1, 10)

    # W3: not C1, not C2, C3
    def test_07_whole_number_is_too_high(self):
        with self.assertRaisesRegex(ValueError, "must be from 1 to 10"):
            check_whole("Years", 11, 1, 10)

    # W4: not C1, not C2, not C3
    def test_08_whole_number_is_allowed(self):
        self.assertIsNone(check_whole("Years", 5, 1, 10))


if __name__ == "__main__":
    unittest.main()
