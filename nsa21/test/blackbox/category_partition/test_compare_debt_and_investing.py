"""NED-08 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
compare_debt_and_investing.txt. TSLgenerator turned it into the 21 test
frames in compare_debt_and_investing.tsl.

Frames 13 to 21 compare one year, with a normal payment of 100 and 100 of
spare money each month. Paying off debt first pays 200 a month, so it is
expected to clear a debt of 1000 in 6 months, 2000 in 11 and 3000 not at
all. The normal payment alone clears only the debt of 1000, in 11 months.
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing

# Frames marked [error] in the specification.
ERROR_FRAMES = [
    (1, (0, 5, 100, 100, 5, 1)),
    (2, (1000, -1, 100, 100, 5, 1)),
    (3, (1000, 101, 100, 100, 5, 1)),
    (5, (1000, 5, -1, 100, 5, 1)),
    (7, (1000, 5, 100, 0, 5, 1)),
    (8, (1000, 5, 100, 100, -100, 1)),
    (9, (1000, 5, 100, 100, 101, 1)),
    (11, (1000, 5, 100, 100, 5, 0)),
    (12, (1000, 5, 100, 100, 5, 61)),
]

# Frames marked [single], with the expected advice.
SINGLE_FRAMES = [
    (4, (1000, 0, 100, 100, 5, 1), "invest"),
    (6, (1000, 5, 0, 100, 5, 1), "no difference"),
    (10, (1000, 5, 100, 100, -5, 1), "pay off debt"),
]

# Frame, debt, debt interest, growth, month cleared by paying off debt
# first, month cleared by investing first, advice.
VALID_FRAMES = [
    (13, 1000, 5, 10, 6, 11, "invest"),
    (14, 2000, 5, 10, 11, None, "invest"),
    (15, 3000, 5, 10, None, None, "invest"),
    (16, 1000, 10, 10, 6, 11, "no difference"),
    (17, 2000, 10, 10, 11, None, "no difference"),
    (18, 3000, 10, 10, None, None, "no difference"),
    (19, 1000, 20, 5, 6, 11, "pay off debt"),
    (20, 2000, 20, 5, 11, None, "pay off debt"),
    (21, 3000, 20, 5, None, None, "pay off debt"),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 3, 5, 7 to 9, 11 and 12: expected ValueError."""
        for frame, inputs in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    compare_debt_and_investing(*inputs)

    def test_single_frames(self):
        """Frames 4, 6 and 10: expected advice above."""
        for frame, inputs, advice in SINGLE_FRAMES:
            with self.subTest(frame=frame):
                self.assertEqual(
                    advice, compare_debt_and_investing(*inputs)["advice"])

    def test_valid_frames(self):
        """Frames 13 to 21: expected results above."""
        for frame, debt, interest, growth, first, second, advice in (
                VALID_FRAMES):
            with self.subTest(frame=frame):
                result = compare_debt_and_investing(
                    debt, interest, 100, 100, growth, 1)
                self.assertEqual(first, result["debt_first_cleared"])
                self.assertEqual(second, result["invest_first_cleared"])
                self.assertEqual(advice, result["advice"])


if __name__ == "__main__":
    unittest.main()
