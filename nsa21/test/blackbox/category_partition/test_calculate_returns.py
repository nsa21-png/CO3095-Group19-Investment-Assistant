"""NED-03 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
calculate_returns.txt. TSLgenerator turned it into the 20 test frames in
calculate_returns.tsl.

Choices: amount 1000, one value or three, last value 900, 1000, or 1100
(1331 after three years), inflation 0 or 3. Expected values come from the
standard compound growth formulas.
"""

import unittest

from investment_assistant.calculators import calculate_returns

# Frames 1 to 4, 6 and 7 are marked [error] in the specification.
ERROR_FRAMES = [
    (1, (0, [1100], 3)),
    (2, (1000, [], 3)),
    (3, (1000, [1050] * 61, 3)),
    (4, (1000, [-1], 3)),
    (6, (1000, [1100], -100)),
    (7, (1000, [1100], 101)),
]

# Frame, yearly values, inflation, total, annualised and real annualised
# returns. Frames 5 and 8 are marked [single].
VALID_FRAMES = [
    (5, [0], 3, -100, -100, -100),
    (8, [1100], -2, 10, 10, 12.24),
    (9, [900], 0, -10, -10, -10),
    (10, [900], 3, -10, -10, -12.62),
    (11, [1000], 0, 0, 0, 0),
    (12, [1000], 3, 0, 0, -2.91),
    (13, [1100], 0, 10, 10, 10),
    (14, [1100], 3, 10, 10, 6.80),
    (15, [1100, 1050, 900], 0, -10, -3.45, -3.45),
    (16, [1100, 1050, 900], 3, -10, -3.45, -6.26),
    (17, [1100, 1050, 1000], 0, 0, 0, 0),
    (18, [1100, 1050, 1000], 3, 0, 0, -2.91),
    (19, [1100, 1050, 1331], 0, 33.10, 10, 10),
    (20, [1100, 1050, 1331], 3, 33.10, 10, 6.80),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 4, 6 and 7: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    calculate_returns(*inputs)

    def test_valid_frames(self):
        """Frames 5 and 8 to 20: expected values as listed above."""
        for frame, values, inflation, total, annualised, real in VALID_FRAMES:
            with self.subTest(frame=frame):
                result = calculate_returns(1000, values, inflation)
                self.assertAlmostEqual(total, result["total_return"], 2)
                self.assertAlmostEqual(
                    annualised, result["annualised_return"], 2)
                self.assertAlmostEqual(
                    real, result["real_annualised_return"], 2)


if __name__ == "__main__":
    unittest.main()
