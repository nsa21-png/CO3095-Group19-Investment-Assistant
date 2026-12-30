"""NED-05 black-box tests: category partition.

Tools: TSLgenerator and unittest. The specification is
estimate_capital_gains_tax.txt. TSLgenerator turned it into the 23 test
frames in estimate_capital_gains_tax.tsl.

Choices: a net gain of 2000 is inside the allowance and 8000 leaves 5000
to tax. An income of 10000 leaves room for all of it (5000 x 18% = 900),
35000 leaves 2700 of the band (2700 x 18% + 2300 x 24% = 1038) and 40000
leaves none (5000 x 24% = 1200).
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

SALE = (18000, 10000)

# Frames 1 to 4 and 6 are marked [error] in the specification.
ERROR_FRAMES = [
    (1, [], 10000),
    (2, [SALE] * 21, 10000),
    (3, [SALE], -10000),
    (4, [(-18000, 10000)], 10000),
    (6, [(18000, -10000)], 10000),
]

# Frame, sales, income, net gain, tax. All three are marked [single].
SINGLE_FRAMES = [
    (5, [(0, 10000)], 10000, -10000, 0),
    (7, [(8000, 0)], 10000, 8000, 900),
    (8, [(9000, 10000)], 10000, -1000, 0),
]

# Frame, number and losses, income, net gain, tax.
OTHER_FRAMES = [
    (9, "one", 10000, 2000, 0),
    (10, "one", 10000, 8000, 900),
    (11, "one", 35000, 8000, 1038),
    (12, "one", 40000, 2000, 0),
    (13, "one", 40000, 8000, 1200),
    (14, "several", 10000, 2000, 0),
    (15, "several", 10000, 8000, 900),
    (16, "several", 35000, 8000, 1038),
    (17, "several with a loss", 10000, 2000, 0),
    (18, "several with a loss", 10000, 8000, 900),
    (19, "several with a loss", 35000, 8000, 1038),
    (20, "several", 40000, 2000, 0),
    (21, "several", 40000, 8000, 1200),
    (22, "several with a loss", 40000, 2000, 0),
    (23, "several with a loss", 40000, 8000, 1200),
]


def sales_for(kind, net_gain):
    """Return sales of the given kind that add up to the net gain."""
    if kind == "one":
        return [(10000 + net_gain, 10000)]
    if kind == "several":
        return [(10500, 10000), (9500 + net_gain, 10000)]
    return [(13000, 10000), (9000, 11000), (9000 + net_gain, 10000)]


class TestCategoryPartition(unittest.TestCase):
    """Tests built from the TSLgenerator frames."""

    def test_error_frames(self):
        """Frames 1 to 4 and 6: expected ValueError."""
        for frame, sales, income in ERROR_FRAMES:
            with self.subTest(frame=frame):
                with self.assertRaises(ValueError):
                    estimate_capital_gains_tax(sales, income)

    def test_single_frames(self):
        """Frames 5, 7 and 8: expected net gains and tax above."""
        for frame, sales, income, net_gain, tax in SINGLE_FRAMES:
            with self.subTest(frame=frame):
                result = estimate_capital_gains_tax(sales, income)
                self.assertEqual(net_gain, result["net_gain"])
                self.assertEqual(tax, result["tax"])

    def test_other_frames(self):
        """Frames 9 to 23: expected net gains and tax above."""
        for frame, kind, income, net_gain, tax in OTHER_FRAMES:
            with self.subTest(frame=frame):
                result = estimate_capital_gains_tax(
                    sales_for(kind, net_gain), income)
                self.assertEqual(net_gain, result["net_gain"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
