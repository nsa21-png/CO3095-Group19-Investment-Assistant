"""NED-01 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is project_growth.txt.
TSLgenerator turned it into the 28 test frames in project_growth.tsl. Each
test below gives real values to one or more frames.

Choices: lump sum 0 or 1000, contribution 0 or 200, rate -10 or 8,
years 1 or 15, paid at the end (False) or start (True) of the month.
Expected values come from the standard compound growth and annuity formulas.
"""

import unittest

from investment_assistant.calculators import project_growth

# Frames 1 to 5, 7 and 8 are marked [error] in the specification.
ERROR_FRAMES = [
    (1, (-1, 200, 8, 1)),
    (2, (1000, -1, 8, 1)),
    (3, (0, 0, 8, 1)),
    (4, (1000, 200, -100, 1)),
    (5, (1000, 200, 101, 1)),
    (7, (1000, 200, 8, 0)),
    (8, (1000, 200, 8, 61)),
]

# Frames 9 to 28: frame number, inputs, expected final value.
VALID_FRAMES = [
    (9, (0, 200, -10, 1, False), 2287.91),
    (10, (0, 200, -10, 1, True), 2267.91),
    (11, (0, 200, -10, 15, False), 18168.48),
    (12, (0, 200, -10, 15, True), 18009.66),
    (13, (0, 200, 8, 1, False), 2486.78),
    (14, (0, 200, 8, 1, True), 2502.78),
    (15, (0, 200, 8, 15, False), 67521.26),
    (16, (0, 200, 8, 15, True), 67955.69),
    (17, (1000, 0, -10, 1, False), 900.00),
    (18, (1000, 0, -10, 15, False), 205.89),
    (19, (1000, 0, 8, 1, False), 1080.00),
    (20, (1000, 0, 8, 15, False), 3172.17),
    (21, (1000, 200, -10, 1, False), 3187.91),
    (22, (1000, 200, -10, 1, True), 3167.91),
    (23, (1000, 200, -10, 15, False), 18374.37),
    (24, (1000, 200, -10, 15, True), 18215.55),
    (25, (1000, 200, 8, 1, False), 3566.78),
    (26, (1000, 200, 8, 1, True), 3582.78),
    (27, (1000, 200, 8, 15, False), 70693.43),
    (28, (1000, 200, 8, 15, True), 71127.86),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 5, 7 and 8: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    project_growth(*inputs)

    def test_single_frame_zero_rate(self):
        """Frame 6, marked [single]: expected no change at 2200."""
        result = project_growth(1000, 100, 0, 1)
        self.assertEqual(2200, result["final_value"])
        self.assertEqual("no change", result["outcome"])

    def test_valid_frames(self):
        """Frames 9 to 28: expected values as listed above."""
        for frame, inputs, expected in VALID_FRAMES:
            with self.subTest(frame=frame):
                actual = project_growth(*inputs)["final_value"]
                self.assertAlmostEqual(expected, actual, places=2)


if __name__ == "__main__":
    unittest.main()
