"""NED-05 white-box tests: loop testing.

Tool: unittest. estimate_capital_gains_tax has one simple loop, which runs
once per sale up to n = 20. As taught in Lecture 8, it is tested for 0, 1,
2, m, n - 1, n and n + 1 passes. The function rejects 0 and n + 1 before
the loop starts. The last test stops the loop on its first and last pass.
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

SALE = (1500, 500)


class TestLoops(unittest.TestCase):
    """Simple loop tests."""

    def test_valid_passes(self):
        """1, 2, m = 10, n - 1 = 19 and n = 20 passes.

        Expected: a net gain of 1000 for each pass, and 18% tax on what is
        above 3000.
        """
        for passes, tax in [(1, 0), (2, 0), (10, 1260), (19, 2880),
                            (20, 3060)]:
            with self.subTest(passes=passes):
                result = estimate_capital_gains_tax([SALE] * passes, 0)
                self.assertEqual(1000 * passes, result["net_gain"])
                self.assertEqual(tax, result["tax"])

    def test_no_passes(self):
        """0 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            estimate_capital_gains_tax([], 0)

    def test_loop_cannot_pass_its_limit(self):
        """n + 1 = 21 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            estimate_capital_gains_tax([SALE] * 21, 0)

    def test_loop_stops_early(self):
        """A bad amount on the first or last of 20 passes: ValueError."""
        for position in (0, 19):
            sales = [SALE] * 20
            sales[position] = (-1500, 500)
            with self.subTest(position=position):
                with self.assertRaises(ValueError):
                    estimate_capital_gains_tax(sales, 0)


if __name__ == "__main__":
    unittest.main()
