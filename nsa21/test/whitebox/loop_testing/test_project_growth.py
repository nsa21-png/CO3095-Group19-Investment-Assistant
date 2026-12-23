"""NED-01 white-box tests: loop testing.

Tool: unittest. project_growth has two nested loops. The inner loop always
runs 12 times (months). The outer loop runs once per year, up to n = 60.

As taught in Lecture 8, the inner loop is tested first with the outer loop
at its minimum. The outer loop is then tested for 0, 1, 2, m, n - 1, n and
n + 1 passes. The function rejects 0 and n + 1 before the loop starts.
"""

import unittest

from investment_assistant.calculators import project_growth


class TestLoops(unittest.TestCase):
    """Nested loop tests, inner loop first."""

    def test_inner_loop_runs_twelve_times(self):
        """Outer loop at 1. Expected: 12 payments of 100 at 0% is 1200."""
        result = project_growth(0, 100, 0, 1)
        self.assertEqual([1200], result["yearly_balances"])

    def test_outer_loop_valid_passes(self):
        """1, 2, m = 30, n - 1 = 59 and n = 60 passes."""
        cases = [
            (1, 1050.00),
            (2, 1102.50),
            (30, 4321.94),
            (59, 17789.70),
            (60, 18679.19),
        ]
        for passes, expected in cases:
            with self.subTest(passes=passes):
                result = project_growth(1000, 0, 5, passes)
                self.assertEqual(passes, len(result["yearly_balances"]))
                self.assertAlmostEqual(
                    expected, result["final_value"], places=2)

    def test_outer_loop_cannot_be_skipped(self):
        """0 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 0, 5, 0)

    def test_outer_loop_cannot_pass_its_limit(self):
        """n + 1 = 61 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            project_growth(1000, 0, 5, 61)


if __name__ == "__main__":
    unittest.main()
