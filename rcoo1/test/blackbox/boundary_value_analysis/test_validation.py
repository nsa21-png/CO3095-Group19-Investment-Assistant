"""Shared input checks: boundary value analysis.

Tool: unittest. Each limit is tested on, just below and just above the edge.
"""

import unittest

from investment_assistant.validation import check_amount, check_whole


class CheckBoundaries(unittest.TestCase):

    def test_amount_around_zero(self):
        check_amount("Cost", 0)
        check_amount("Cost", 0.01)
        with self.assertRaises(ValueError):
            check_amount("Cost", -0.01)

    def test_whole_number_around_lower_limit(self):
        check_whole("Years", 1, 1, 10)
        check_whole("Years", 2, 1, 10)
        with self.assertRaises(ValueError):
            check_whole("Years", 0, 1, 10)

    def test_whole_number_around_upper_limit(self):
        check_whole("Years", 9, 1, 10)
        check_whole("Years", 10, 1, 10)
        with self.assertRaises(ValueError):
            check_whole("Years", 11, 1, 10)


if __name__ == "__main__":
    unittest.main()
