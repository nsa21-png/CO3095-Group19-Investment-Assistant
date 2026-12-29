"""NED-04 white-box tests: loop testing.

Tool: unittest. compare_platform_costs has one simple loop, which runs once
per platform up to n = 10. As taught in Lecture 8, it is tested for 0, 1,
2, m, n - 1, n and n + 1 passes. The function rejects 0, 1 and n + 1 before
the loop starts. The last tests stop the loop on its first and last pass.
"""

import unittest

from investment_assistant.calculators import compare_platform_costs


def flat_platforms(number):
    """Return platforms with flat fees of 10, 20, 30 and so on."""
    return [(f"Platform {i}", 0, 10 * i, 0, 0)
            for i in range(1, number + 1)]


class TestLoops(unittest.TestCase):
    """Simple loop tests."""

    def test_valid_passes(self):
        """2, m = 5, n - 1 = 9 and n = 10 passes.

        Expected: one cost for each pass, and a saving of 10 for every
        platform after the first.
        """
        for passes, saving in [(2, 10), (5, 40), (9, 80), (10, 90)]:
            with self.subTest(passes=passes):
                result = compare_platform_costs(
                    1000, 0, flat_platforms(passes))
                self.assertEqual(passes, len(result["costs"]))
                self.assertEqual("Platform 1", result["cheapest"])
                self.assertEqual(saving, result["saving"])

    def test_too_few_passes(self):
        """0 and 1 passes. Expected: ValueError."""
        for passes in (0, 1):
            with self.subTest(passes=passes):
                with self.assertRaises(ValueError):
                    compare_platform_costs(1000, 0, flat_platforms(passes))

    def test_loop_cannot_pass_its_limit(self):
        """n + 1 = 11 passes. Expected: ValueError."""
        with self.assertRaises(ValueError):
            compare_platform_costs(1000, 0, flat_platforms(11))

    def test_loop_stops_early(self):
        """A bad fee on the first or last of 10 passes: ValueError."""
        for position in (0, 9):
            platforms = flat_platforms(10)
            platforms[position] = ("Bad", 0, -1, 0, 0)
            with self.subTest(position=position):
                with self.assertRaises(ValueError):
                    compare_platform_costs(1000, 0, platforms)


if __name__ == "__main__":
    unittest.main()
