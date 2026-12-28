"""NED-04 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
compare_platform_costs.txt. TSLgenerator turned it into the 26 test frames
in compare_platform_costs.tsl.

A platform is (name, percentage fee, flat fee, cost of a trade, fee cap).

Choices: balance 10000 and 10 trades, or none in frame 3. The first
platform has a fee of 0% or 0.5% (50), extra charges of 0 or 20 flat plus
2 a trade (40), and a cap of 0 (none), 80 (above the fee) or 30 (below
it). It is compared with a flat fee of 100, and one of 200 when there are
several platforms. Expected costs are worked out by hand.
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

TWO = [("Flat 100", 0, 100, 0, 0)]
SEVERAL = TWO + [("Flat 200", 0, 200, 0, 0)]
FIRST = (0.5, 20, 2, 80)

# Frames 1, 2 and 4 to 9 are marked [error] in the specification.
ERROR_FRAMES = [
    (1, 0, 10, FIRST, TWO),
    (2, 10000, -1, FIRST, TWO),
    (4, 10000, 10, FIRST, []),
    (5, 10000, 10, FIRST, TWO * 10),
    (6, 10000, 10, (-0.5, 20, 2, 80), TWO),
    (7, 10000, 10, (11, 20, 2, 80), TWO),
    (8, 10000, 10, (0.5, -20, 2, 80), TWO),
    (9, 10000, 10, (0.5, 20, 2, -80), TWO),
]

# Frame, trades, first platform, the others, its cost and the saving.
# Frames 3 and 10 are marked [single].
VALID_FRAMES = [
    (3, 0, (0.5, 20, 2, 80), TWO, 70, 30),
    (10, 10, (1, 0, 0, 0), TWO, 100, 0),
    (11, 10, (0, 0, 0, 0), TWO, 0, 100),
    (12, 10, (0, 20, 2, 0), TWO, 40, 60),
    (13, 10, (0.5, 0, 0, 0), TWO, 50, 50),
    (14, 10, (0.5, 0, 0, 80), TWO, 50, 50),
    (15, 10, (0.5, 0, 0, 30), TWO, 30, 70),
    (16, 10, (0.5, 20, 2, 0), TWO, 90, 10),
    (17, 10, (0.5, 20, 2, 80), TWO, 90, 10),
    (18, 10, (0.5, 20, 2, 30), TWO, 70, 30),
    (19, 10, (0, 0, 0, 0), SEVERAL, 0, 200),
    (20, 10, (0, 20, 2, 0), SEVERAL, 40, 160),
    (21, 10, (0.5, 0, 0, 0), SEVERAL, 50, 150),
    (22, 10, (0.5, 0, 0, 80), SEVERAL, 50, 150),
    (23, 10, (0.5, 0, 0, 30), SEVERAL, 30, 170),
    (24, 10, (0.5, 20, 2, 0), SEVERAL, 90, 110),
    (25, 10, (0.5, 20, 2, 80), SEVERAL, 90, 110),
    (26, 10, (0.5, 20, 2, 30), SEVERAL, 70, 130),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1, 2 and 4 to 9: expected ValueError."""
        for frame, balance, trades, first, others in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    compare_platform_costs(
                        balance, trades, [("First",) + first] + others)

    def test_valid_frames(self):
        """Frames 3 and 10 to 26: expected costs and savings above."""
        for frame, trades, first, others, cost, saving in VALID_FRAMES:
            with self.subTest(frame=frame):
                result = compare_platform_costs(
                    10000, trades, [("First",) + first] + others)
                self.assertEqual(("First", cost), result["costs"][0])
                self.assertAlmostEqual(saving, result["saving"], places=2)


if __name__ == "__main__":
    unittest.main()
