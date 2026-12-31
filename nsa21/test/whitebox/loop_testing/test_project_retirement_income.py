"""NED-07 white-box tests: loop testing.

Tool: unittest. project_retirement_income has one simple loop, which runs
once for each year from retirement to 90. As taught in Lecture 8, a simple
loop is tested around its smallest and largest number of passes and in
between.

The ages allowed give 15 passes at least (retiring at 75) and 71 at most
(retiring at 19). So 0, 1 and 2 passes cannot happen, and the function
refuses 14 and 72 passes before the loop starts.
"""

import unittest

from investment_assistant.calculators import project_retirement_income


class TestLoops(unittest.TestCase):
    """Tests for the retirement years loop."""

    def test_valid_passes(self):
        """15, 16, m = 40, n - 1 = 70 and n = 71 passes.

        Expected: one income for each pass, and 10 used on each pass.
        """
        for passes in (15, 16, 40, 70, 71):
            retirement_age = 90 - passes
            with self.subTest(passes=passes):
                result = project_retirement_income(
                    18, retirement_age, 1000, 0, 0, 10, 0)
                self.assertEqual(
                    [(age, 10) for age in range(retirement_age, 90)],
                    result["incomes"])
                self.assertEqual(1000 - 10 * passes, result["left"])

    def test_refused_passes(self):
        """14 and 72 passes. Expected: ValueError."""
        for age, retirement_age in [(18, 76), (17, 18)]:
            with self.subTest(passes=90 - retirement_age):
                with self.assertRaises(ValueError):
                    project_retirement_income(
                        age, retirement_age, 1000, 0, 0, 10, 0)

    def test_savings_run_out_on_each_part_of_the_loop(self):
        """On the first, a middle and the last of 15 passes.

        Expected: short from that age, and the loop still finishes.
        """
        for full_years, short_from in [(0, 75), (7, 82), (14, 89)]:
            with self.subTest(full_years=full_years):
                result = project_retirement_income(
                    74, 75, full_years * 100 + 50, 0, 0, 100, 0)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual(15, len(result["incomes"]))


if __name__ == "__main__":
    unittest.main()
