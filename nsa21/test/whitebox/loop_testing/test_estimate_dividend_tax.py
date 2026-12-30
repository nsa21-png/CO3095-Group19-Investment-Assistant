"""NED-06 white-box tests: loop testing.

Tool: unittest. estimate_dividend_tax has two simple loops, one after the
other. As taught in Lecture 8, a simple loop is tested for 0, 1, 2, m,
n - 1, n and n + 1 passes.

Loop 1 runs once per dividend, up to n = 50. The function rejects 0 and
n + 1 before the loop starts.
Loop 2 always runs 3 times, once per tax band, so its number of passes
cannot change. It is tested by having tax to pay on 0, 1, 2 and 3 passes.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestLoops(unittest.TestCase):
    """Tests for the two loops."""

    def test_valid_dividend_passes(self):
        """1, 2, m = 25, n - 1 = 49 and n = 50 passes of loop 1.

        Expected: 100 more in the total for each pass, and 10.75% tax on
        what is above 500.
        """
        for passes, tax in [(1, 0), (2, 0), (25, 215), (49, 473),
                            (50, 483.75)]:
            with self.subTest(passes=passes):
                result = estimate_dividend_tax([100] * passes, 20000)
                self.assertEqual(100 * passes, result["total"])
                self.assertEqual(tax, result["tax"])

    def test_refused_dividend_passes(self):
        """0 and n + 1 = 51 passes of loop 1. Expected: ValueError."""
        for passes in (0, 51):
            with self.subTest(passes=passes):
                with self.assertRaises(ValueError):
                    estimate_dividend_tax([100] * passes, 20000)

    def test_dividend_loop_stops_early(self):
        """A bad dividend on the first or last of 50 passes: ValueError."""
        for position in (0, 49):
            dividends = [100] * 50
            dividends[position] = -100
            with self.subTest(position=position):
                with self.assertRaises(ValueError):
                    estimate_dividend_tax(dividends, 20000)

    def test_bands_with_tax(self):
        """Tax on 0, 1, 2 and 3 passes of loop 2. Expected: those rates."""
        cases = [(500, 20000, []), (2500, 20000, [10.75]),
                 (2500, 49270, [10.75, 35.75]),
                 (100000, 35200, [10.75, 35.75, 39.35])]
        for total, income, rates in cases:
            with self.subTest(rates=rates):
                result = estimate_dividend_tax([total], income)
                self.assertEqual(rates, [band[0] for band in result["taxed"]])


if __name__ == "__main__":
    unittest.main()
