"""NED-04 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                         True test       False test
B1  balance <= 0                 test_b1         test_two_platforms
B2  trades < 0                   test_b2         test_two_platforms
B3  2 to 10 platforms broken     test_b3         test_two_platforms
B4  platforms loop               every test      loop exit, same test
B5  a fee is negative            test_b5         test_two_platforms
B6  percent_fee > 10             test_b6         test_two_platforms
B7  the fee cap is reached       test_b7         test_two_platforms
B8  saving == 0                  test_b8         test_two_platforms
B9  two lowest costs are equal   test_b9         test_two_platforms
"""

import unittest

from investment_assistant.calculators import compare_platform_costs

CHEAP = ("Cheap", 0.5, 0, 0, 0)
DEAR = ("Dear", 1, 10, 2, 0)


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1(self):
        """Expected: ValueError."""
        self.assertRaises(
            ValueError, compare_platform_costs, 0, 5, [CHEAP, DEAR])

    def test_b2(self):
        """Expected: ValueError."""
        self.assertRaises(
            ValueError, compare_platform_costs, 10000, -5, [CHEAP, DEAR])

    def test_b3(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, compare_platform_costs, 10000, 5, [])

    def test_b5(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, compare_platform_costs, 10000, 5,
                          [CHEAP, ("Bad", 1, 0, -1, 0)])

    def test_b6(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, compare_platform_costs, 10000, 5,
                          [CHEAP, ("Bad", 10.5, 0, 0, 0)])

    def test_two_platforms(self):
        """Expected: 50 against 100 + 10 + 5 x 2 = 120."""
        result = compare_platform_costs(10000, 5, [DEAR, CHEAP])
        self.assertEqual([("Cheap", 50), ("Dear", 120)], result["costs"])
        self.assertEqual("one cheapest", result["outcome"])

    def test_b7(self):
        """Expected: a fee of 100 stops at its cap of 30."""
        result = compare_platform_costs(
            10000, 5, [CHEAP, ("Capped", 1, 0, 0, 30)])
        self.assertEqual(("Capped", 30), result["costs"][0])

    def test_b8(self):
        """Expected: the same cost and no saving."""
        result = compare_platform_costs(10000, 5, [CHEAP, CHEAP])
        self.assertEqual("same cost", result["outcome"])

    def test_b9(self):
        """Expected: joint cheapest, saving 70."""
        result = compare_platform_costs(10000, 5, [CHEAP, DEAR, CHEAP])
        self.assertEqual("joint cheapest", result["outcome"])
        self.assertEqual(70, result["saving"])


if __name__ == "__main__":
    unittest.main()
