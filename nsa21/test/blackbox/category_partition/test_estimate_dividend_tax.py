"""NED-06 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
estimate_dividend_tax.txt. TSLgenerator turned it into the 31 test frames
in estimate_dividend_tax.tsl. Frames 6 to 18 use one dividend. Frames 19 to
31 repeat the same choices with several dividends, so both sets share the
values below.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax

# Frames 1, 2, 3 and 5 are marked [error] in the specification.
ERROR_FRAMES = [(1, [], 20000), (2, [100] * 51, 20000),
                (3, [-100], 20000), (5, [100], -20000)]

# Frame, other income, total dividends, tax. The tax is worked out by hand:
# 2000 at one rate is 215, 715 or 787, and the rest add up two or more
# rates, for example 500 x 10.75% + 1500 x 35.75% = 590 in frame 12.
ONE_DIVIDEND_FRAMES = [
    (6, 10000, 2000, 0),
    (7, 10570, 4500, 215),
    (8, 570, 60000, 7681.25),
    (9, 0, 110020, 27150.7),
    (10, 20000, 500, 0),
    (11, 29570, 3000, 268.75),
    (12, 49270, 2500, 590),
    (13, 109500, 500, 0),
    (14, 108000, 2500, 715),
    (15, 42760, 67260, 23366.7),
    (16, 130000, 500, 0),
    (17, 130000, 2500, 787),
    (18, 122640, 5000, 1698.75),
]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1, 2, 3 and 5: expected ValueError."""
        for frame, dividends, income in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    estimate_dividend_tax(dividends, income)

    def test_single_frame(self):
        """Frame 4, a dividend of 0: expected no tax."""
        self.assertEqual(0, estimate_dividend_tax([0], 20000)["tax"])

    def test_one_dividend(self):
        """Frames 6 to 18: expected tax above."""
        for frame, income, total, tax in ONE_DIVIDEND_FRAMES:
            with self.subTest(frame=frame):
                result = estimate_dividend_tax([total], income)
                self.assertEqual(tax, result["tax"])

    def test_several_dividends(self):
        """Frames 19 to 31: the same totals in three payments."""
        for frame, income, total, tax in ONE_DIVIDEND_FRAMES:
            with self.subTest(frame=frame + 13):
                result = estimate_dividend_tax(
                    [total - 300, 200, 100], income)
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
