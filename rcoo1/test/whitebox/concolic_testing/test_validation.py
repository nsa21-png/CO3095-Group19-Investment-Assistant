"""RHEMA-03 check_amount and check_whole: concolic testing.

For each function, the first test runs a seed input. Each later input was
found by negating one constraint from that run. See validation_trace.md.

Tool: unittest.
"""

import unittest

from investment_assistant.validation import check_amount, check_whole


class ValidationConcolic(unittest.TestCase):

    # Seed run, path A4
    def test_01_amount_is_allowed(self):
        self.assertIsNone(check_amount("Cost", 5))

    # Seed run with C3 made true: path A3
    def test_02_amount_is_negative(self):
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            check_amount("Cost", -1)

    # Seed run with C2 made true: path A2
    def test_03_amount_is_infinite(self):
        with self.assertRaisesRegex(ValueError, "must be a finite"):
            check_amount("Cost", float("inf"))

    # Seed run with C1 made true: path A1
    def test_04_amount_is_text(self):
        with self.assertRaisesRegex(ValueError, "must be a number"):
            check_amount("Cost", "5")

    # Seed run, path W4
    def test_05_whole_number_is_allowed(self):
        self.assertIsNone(check_whole("Years", 5, 1, 10))

    # Seed run with C3 made true: path W3
    def test_06_whole_number_is_too_high(self):
        with self.assertRaisesRegex(ValueError, "must be from 1 to 10"):
            check_whole("Years", 11, 1, 10)

    # Seed run with C2 made true: path W2
    def test_07_whole_number_is_too_low(self):
        with self.assertRaisesRegex(ValueError, "must be from 1 to 10"):
            check_whole("Years", 0, 1, 10)

    # Seed run with C1 made true: path W1
    def test_08_whole_number_is_a_decimal(self):
        with self.assertRaisesRegex(ValueError, "must be a whole"):
            check_whole("Years", 5.5, 1, 10)


if __name__ == "__main__":
    unittest.main()
