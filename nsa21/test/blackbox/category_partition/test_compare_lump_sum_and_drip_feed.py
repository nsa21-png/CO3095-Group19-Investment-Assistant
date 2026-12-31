"""NED-09 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
compare_lump_sum_and_drip_feed.txt. TSLgenerator turned it into the 27 test
frames in compare_lump_sum_and_drip_feed.tsl.

Frames 14 to 27 invest 12000 over 12 months with no cash interest. The fall
is 10% (small) or 50% (large), in month 1, 6 or 12. Without growth, each
payment of 1000 made by the month of the fall loses 100 or 500. With 6%
growth, the lump sum has 11 months of growth and one fall, so frame 22
expects 12000 x 0.9 x 1.06^(11/12) = 11392.55.
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed

# Frames marked [error] in the specification.
ERROR_FRAMES = [
    (1, (0, 12, 6, 0, 0, 1)),
    (2, (12000, 1, 6, 0, 0, 1)),
    (3, (12000, 61, 6, 0, 0, 1)),
    (4, (12000, 12, -100, 0, 0, 1)),
    (5, (12000, 12, 101, 0, 0, 1)),
    (7, (12000, 12, 6, -1, 0, 1)),
    (8, (12000, 12, 6, 101, 0, 1)),
    (10, (12000, 12, 6, 0, -1, 1)),
    (11, (12000, 12, 6, 0, 91, 1)),
    (12, (12000, 12, 6, 0, 10, 0)),
    (13, (12000, 12, 6, 0, 10, 13)),
]

# Frame, growth, fall, month of the fall, lump sum, drip-feeding.
VALID_FRAMES = [
    (14, 0, 0, 1, 12000, 12000),
    (15, 0, 10, 1, 10800, 11900),
    (16, 0, 10, 6, 10800, 11400),
    (17, 0, 10, 12, 10800, 10800),
    (18, 0, 50, 1, 6000, 11500),
    (19, 0, 50, 6, 6000, 9000),
    (20, 0, 50, 12, 6000, 6000),
    (21, 6, 0, 1, 12720, 12386.53),
    (22, 6, 10, 1, 11392.55, 12275.91),
    (23, 6, 10, 6, 11392.55, 11730.79),
    (24, 6, 10, 12, 11392.55, 11093.88),
    (25, 6, 50, 1, 6329.19, 11853.96),
    (26, 6, 50, 6, 6329.19, 9229.57),
    (27, 6, 50, 12, 6329.19, 6163.26),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 5, 7, 8 and 10 to 13: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    compare_lump_sum_and_drip_feed(*inputs)

    def test_negative_growth(self):
        """Frame 6: expected 12000 x 0.94 = 11280 for the lump sum."""
        result = compare_lump_sum_and_drip_feed(12000, 12, -6, 0, 0, 1)
        self.assertEqual(11280, result["lump_sum"])
        self.assertEqual("drip-feeding", result["ahead"])

    def test_cash_interest(self):
        """Frame 9: expected drip-feeding ahead, by the interest earned."""
        result = compare_lump_sum_and_drip_feed(12000, 12, 0, 6, 0, 1)
        self.assertEqual(12000, result["lump_sum"])
        self.assertEqual("drip-feeding", result["ahead"])

    def test_valid_frames(self):
        """Frames 14 to 27: expected values above."""
        for frame, growth, fall, month, lump_sum, drip_feed in VALID_FRAMES:
            with self.subTest(frame=frame):
                result = compare_lump_sum_and_drip_feed(
                    12000, 12, growth, 0, fall, month)
                self.assertEqual(lump_sum, result["lump_sum"])
                self.assertEqual(drip_feed, result["drip_feed"])


if __name__ == "__main__":
    unittest.main()
