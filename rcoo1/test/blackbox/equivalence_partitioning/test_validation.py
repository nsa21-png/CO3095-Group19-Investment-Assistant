"""Shared input checks: equivalence partitioning.

Tool: unittest. One value is taken from each valid or invalid partition.
"""

import unittest

from investment_assistant.validation import check_amount, check_whole


class CheckPartitions(unittest.TestCase):

    def test_valid_amounts(self):
        for value in (0, 5, 12.5):
            self.assertIsNone(check_amount("Cost", value))

    def test_amount_not_a_number(self):
        for value in ("5", None, True, [5]):
            with self.assertRaisesRegex(ValueError, "must be a number"):
                check_amount("Cost", value)

    def test_amount_not_finite(self):
        for value in (float("inf"), float("-inf"), float("nan")):
            with self.assertRaisesRegex(ValueError, "finite"):
                check_amount("Cost", value)

    def test_negative_amount(self):
        with self.assertRaisesRegex(ValueError, "Cost cannot be negative"):
            check_amount("Cost", -5)

    def test_valid_whole_number(self):
        self.assertIsNone(check_whole("Years", 5, 1, 10))

    def test_not_a_whole_number(self):
        for value in (5.0, "5", True):
            with self.assertRaisesRegex(ValueError, "whole number"):
                check_whole("Years", value, 1, 10)

    def test_whole_number_outside_range(self):
        for value in (-20, 30):
            with self.assertRaisesRegex(ValueError, "from 1 to 10"):
                check_whole("Years", value, 1, 10)


if __name__ == "__main__":
    unittest.main()
