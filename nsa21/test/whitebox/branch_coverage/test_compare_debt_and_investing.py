"""NED-08 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                              True test       False test
B1  debt, spare or payment wrong      test_b1_to_b4   test_b7
B2  debt_rate outside its range       test_b1_to_b4   test_b7
B3  growth_rate outside its range     test_b1_to_b4   test_b7
B4  years outside its range           test_b1_to_b4   test_b7
B5  loop over the two options         every test      loop exit, same test
B6  loop over the months              every test      loop exit, same test
B7  debt cleared for the first time   test_b7         test_b7
B8  difference >= 1                   test_b8         test_b9
B9  difference <= -1                  test_b9         test_b7
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1_to_b4(self):
        """Expected: ValueError each time."""
        for inputs in [(500, 5, 50, 0, 5, 1), (500, 101, 50, 50, 5, 1),
                       (500, 5, 50, 50, 101, 1), (500, 5, 50, 50, 5, 61)]:
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, compare_debt_and_investing, *inputs)

    def test_b7(self):
        """600 at 100 a month, then 0 a month. Expected: month 6, never."""
        result = compare_debt_and_investing(600, 0, 0, 100, 0, 1)
        self.assertEqual(6, result["debt_first_cleared"])
        self.assertIsNone(result["invest_first_cleared"])
        self.assertEqual("no difference", result["advice"])

    def test_b8(self):
        """No payment for a year at 100%. Expected: about 2000 owed.

        Investing first keeps 12 x 100 = 1200, so about -800 is left.
        """
        result = compare_debt_and_investing(1000, 100, 0, 100, 0, 1)
        self.assertAlmostEqual(-800, result["invest_first"], delta=0.5)
        self.assertEqual("pay off debt", result["advice"])

    def test_b9(self):
        """Expected: invest, as the debt has no interest."""
        result = compare_debt_and_investing(1000, 0, 0, 100, 100, 1)
        self.assertEqual("invest", result["advice"])


if __name__ == "__main__":
    unittest.main()
