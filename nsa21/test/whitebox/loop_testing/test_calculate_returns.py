"""NED-03 white-box tests: loop testing.

Tool: unittest. calculate_returns has one simple loop, which runs once per
yearly value up to n = 60. As taught in Lecture 8, it is tested for 0, 1, 2,
m, n - 1, n and n + 1 passes. The function rejects 0 and n + 1 before the
loop starts.
"""

import unittest

from investment_assistant.calculators import calculate_returns


class TestLoops(unittest.TestCase):
    """Simple loop tests."""

    def test_valid_passes(self):
        """1, 2, m = 30, n - 1 = 59 and n = 60 passes.

        The value rises by 5% in the first year, then stays the same.
        """
        cases = [(1, 5.00), (2, 2.47), (30, 0.16), (59, 0.08), (60, 0.08)]
        for passes, expected in cases:
            with self.subTest(passes=passes):
                result = calculate_returns(1000, [1050] * passes, 3)
                self.assertEqual([5.0] + [0.0] * (passes - 1),
                                 result["yearly_returns"])
                self.assertAlmostEqual(
                    expected, result["annualised_return"], places=2)

    def test_loop_cannot_be_skipped(self):
        """0 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            calculate_returns(1000, [], 3)

    def test_loop_cannot_pass_its_limit(self):
        """n + 1 = 61 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            calculate_returns(1000, [1050] * 61, 3)


if __name__ == "__main__":
    unittest.main()
