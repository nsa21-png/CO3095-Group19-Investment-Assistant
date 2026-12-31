"""NED-08 white-box tests: loop testing.

Tool: unittest. compare_debt_and_investing has one loop inside another. As
taught in Lecture 8, nested loops are tested from the inside out, with the
outer loop held still.

Inner loop: one pass for each month. The years allowed give 12 passes at
least and 720 at most, in steps of 12. So 0, 1 and 2 passes cannot happen,
and the function refuses 0 and 732 passes before the loop starts.
Outer loop: always 2 passes, one for each option, so its number of passes
cannot change. Both of its results are checked in every test.
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestLoops(unittest.TestCase):
    """Tests for the loops over the options and the months."""

    def test_valid_passes(self):
        """12, 24, m = 360, n - 12 = 708 and n = 720 passes.

        Expected: 20 more for each pass, less the debt of 100.
        """
        for years in (1, 2, 30, 59, 60):
            with self.subTest(passes=years * 12):
                result = compare_debt_and_investing(100, 0, 10, 10, 0, years)
                worth = 20 * years * 12 - 100
                self.assertEqual(worth, result["debt_first"])
                self.assertEqual(worth, result["invest_first"])

    def test_refused_passes(self):
        """0 and 732 passes. Expected: ValueError."""
        for years in (0, 61):
            with self.subTest(passes=years * 12):
                with self.assertRaises(ValueError):
                    compare_debt_and_investing(100, 0, 10, 10, 0, years)

    def test_debt_cleared_on_each_part_of_the_loop(self):
        """On the first, a middle and the last of 12 passes.

        The first pass of the outer loop pays 20 a month and the second
        pays 10. Expected: the months listed.
        """
        for debt, first, second in [(10, 1, 1), (120, 6, 12),
                                    (240, 12, None)]:
            with self.subTest(debt=debt):
                result = compare_debt_and_investing(debt, 0, 10, 10, 0, 1)
                self.assertEqual(first, result["debt_first_cleared"])
                self.assertEqual(second, result["invest_first_cleared"])


if __name__ == "__main__":
    unittest.main()
