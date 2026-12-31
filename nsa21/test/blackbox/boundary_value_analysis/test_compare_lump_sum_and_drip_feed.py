"""NED-09 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input                     Boundary   Below     At      Above
amount                    0          -0.01     0       0.01
months, lowest            2          1         2       3
months, highest           60         59        60      61
yearly growth, lowest     -100       -100.01   -100    -99.99
yearly growth, highest    100        99.99     100     100.01
cash interest, lowest     0          -0.01     0       0.01
cash interest, highest    100        99.99     100     100.01
market fall, lowest       0          -0.01     0       0.01
market fall, highest      90         89.99     90      90.01
month of the fall, first  1          0         1       2
month of the fall, last   12         11        12      13
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_limits(self, position, refused, accepted):
        """Try values for one input, with the others kept valid."""
        for value in refused + accepted:
            inputs = [12000, 12, 5, 3, 10, 2]
            inputs[position] = value
            with self.subTest(position=position, value=value):
                if value in refused:
                    self.assertRaises(
                        ValueError, compare_lump_sum_and_drip_feed, *inputs)
                else:
                    self.assertIn(
                        compare_lump_sum_and_drip_feed(*inputs)["ahead"],
                        ("lump sum", "drip-feeding", "same"))

    def test_amount_and_months(self):
        """Expected: an amount above 0 and 2 to 60 months accepted."""
        self.assert_limits(0, [-0.01, 0], [0.01])
        self.assert_limits(1, [1, 61], [2, 3, 59, 60])

    def test_rates(self):
        """Expected: growth above -100 to 100, interest from 0 to 100."""
        self.assert_limits(2, [-100.01, -100, 100.01], [-99.99, 99.99, 100])
        self.assert_limits(3, [-0.01, 100.01], [0, 0.01, 99.99, 100])

    def test_market_fall(self):
        """Expected: a fall of 0 to 90 accepted, in months 1 to 12."""
        self.assert_limits(4, [-0.01, 90.01], [0, 0.01, 89.99, 90])
        self.assert_limits(5, [0, 13], [1, 2, 11, 12])

    def test_value_after_a_fall(self):
        """12 payments of 1000, and the market halves in one month.

        Expected: 500 lost for each payment made by then.
        """
        for month, value in [(1, 11500), (2, 11000), (11, 6500),
                             (12, 6000)]:
            with self.subTest(month=month):
                result = compare_lump_sum_and_drip_feed(
                    12000, 12, 0, 0, 50, month)
                self.assertEqual(value, result["drip_feed"])
                self.assertEqual(6000, result["lump_sum"])


if __name__ == "__main__":
    unittest.main()
