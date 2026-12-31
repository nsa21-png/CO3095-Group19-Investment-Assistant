"""NED-09 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                              True test       False test
B1  amount <= 0                       test_b1_to_b6   test_b8
B2  months outside its range          test_b1_to_b6   test_b8
B3  annual_rate outside its range     test_b1_to_b6   test_b8
B4  cash_rate outside its range       test_b1_to_b6   test_b8
B5  fall outside its range            test_b1_to_b6   test_b8
B6  fall_month not one of the months  test_b1_to_b6   test_b8
B7  loop over the months              every test      loop exit, same test
B8  the market falls this month       test_b8         test_b8
B9  difference > 0                    test_b9         test_b8
B10 difference < 0                    test_b8         test_b10
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1_to_b6(self):
        """Expected: ValueError each time."""
        for inputs in [(-1, 3, 0, 0, 0, 1), (3000, 61, 0, 0, 0, 1),
                       (3000, 3, 101, 0, 0, 1), (3000, 3, 0, 101, 0, 1),
                       (3000, 3, 0, 0, -1, 1), (3000, 3, 0, 0, 0, 0)]:
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, compare_lump_sum_and_drip_feed, *inputs)

    def test_b8(self):
        """The market falls 20% in month 2 of 3.

        Expected: 3000 x 0.8 = 2400, and 2000 x 0.8 + 1000 = 2600.
        """
        result = compare_lump_sum_and_drip_feed(3000, 3, 0, 0, 20, 2)
        self.assertEqual(2400, result["lump_sum"])
        self.assertEqual(2600, result["drip_feed"])
        self.assertEqual("drip-feeding", result["ahead"])

    def test_b9(self):
        """A year at 100% growth. Expected: the lump sum doubles."""
        result = compare_lump_sum_and_drip_feed(3000, 12, 100, 0, 0, 1)
        self.assertEqual(6000, result["lump_sum"])
        self.assertEqual("lump sum", result["ahead"])

    def test_b10(self):
        """Expected: same, as nothing changes."""
        result = compare_lump_sum_and_drip_feed(3000, 3, 0, 0, 0, 1)
        self.assertEqual("same", result["ahead"])
        self.assertEqual(0, result["difference"])


if __name__ == "__main__":
    unittest.main()
