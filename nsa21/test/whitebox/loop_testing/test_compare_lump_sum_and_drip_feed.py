"""NED-09 white-box tests: loop testing.

Tool: unittest. compare_lump_sum_and_drip_feed has one simple loop, which
runs once for each month. As taught in Lecture 8, a simple loop is tested
for 0, 1, 2, m, n - 1, n and n + 1 passes.

The function refuses fewer than 2 months, so 0 and 1 passes cannot happen,
and n is 60.
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestLoops(unittest.TestCase):
    """Tests for the months loop."""

    def test_valid_passes(self):
        """2, 3, m = 30, n - 1 = 59 and n = 60 passes.

        The market halves in month 1. Expected: only the first payment of
        100 loses 50, and the lump sum loses half.
        """
        for passes in (2, 3, 30, 59, 60):
            with self.subTest(passes=passes):
                result = compare_lump_sum_and_drip_feed(
                    100 * passes, passes, 0, 0, 50, 1)
                self.assertEqual(100 * passes - 50, result["drip_feed"])
                self.assertEqual(50 * passes, result["lump_sum"])

    def test_refused_passes(self):
        """0, 1 and n + 1 = 61 passes. Expected: ValueError."""
        for passes in (0, 1, 61):
            with self.subTest(passes=passes):
                with self.assertRaises(ValueError):
                    compare_lump_sum_and_drip_feed(6000, passes, 0, 0, 0, 1)

    def test_fall_on_each_part_of_the_loop(self):
        """On the first, a middle and the last of 60 passes.

        Expected: 50 lost for each payment of 100 made by then.
        """
        for month in (1, 30, 60):
            with self.subTest(month=month):
                result = compare_lump_sum_and_drip_feed(
                    6000, 60, 0, 0, 50, month)
                self.assertEqual(6000 - 50 * month, result["drip_feed"])


if __name__ == "__main__":
    unittest.main()
