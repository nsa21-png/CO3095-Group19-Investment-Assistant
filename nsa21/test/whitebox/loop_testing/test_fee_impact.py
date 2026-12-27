"""NED-02 white-box tests: loop testing.

Tool: unittest. fee_impact has one simple loop, which runs once per year up
to n = 60. As taught in Lecture 8, it is tested for 0, 1, 2, m, n - 1, n and
n + 1 passes. project_growth rejects 0 and n + 1 before the loop starts.
"""

import unittest

from investment_assistant.calculators import fee_impact


class TestLoops(unittest.TestCase):
    """Simple loop tests."""

    def test_valid_passes(self):
        """1, 2, m = 30, n - 1 = 59 and n = 60 passes."""
        cases = [
            (1, 10.50),
            (2, 21.94),
            (30, 1125.00),
            (59, 7957.63),
            (60, 8458.75),
        ]
        for passes, expected in cases:
            with self.subTest(passes=passes):
                result = fee_impact(1000, 0, 5, passes, 1, 0)
                self.assertEqual(passes, len(result["yearly_costs"]))
                self.assertAlmostEqual(expected, result["fee_cost"], places=2)

    def test_loop_cannot_be_skipped(self):
        """0 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            fee_impact(1000, 0, 5, 0, 1, 0)

    def test_loop_cannot_pass_its_limit(self):
        """n + 1 = 61 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            fee_impact(1000, 0, 5, 61, 1, 0)


if __name__ == "__main__":
    unittest.main()
