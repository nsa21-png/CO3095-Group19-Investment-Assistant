"""NED-06 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                          True test       False test
B1  1 to 50 dividends broken      test_b1_to_b4   test_b7
B2  other_income < 0              test_b1_to_b4   test_b7
B3  dividends loop                every test      loop exit, same test
B4  payment < 0                   test_b1_to_b4   test_b7
B5  income > 125140               test_b5         test_b6
B6  income > 100000               test_b6         test_b7
B7  other_income < allowance      test_b7         test_b5
B8  bands loop                    test_b5         loop exit, same test
B9  part > 0                      test_b5         test_b7
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1_to_b4(self):
        """Expected: ValueError each time."""
        for dividends, income in [([], 50), ([60], -50), ([60, -60], 50)]:
            with self.subTest(dividends=dividends, income=income):
                self.assertRaises(
                    ValueError, estimate_dividend_tax, dividends, income)

    def test_b5(self):
        """Expected: no allowance, and tax at all three rates.

        2000 x 10.75% + 87440 x 35.75% + 10060 x 39.35% = 35433.41.
        """
        result = estimate_dividend_tax([100000], 35200)
        self.assertEqual(0, result["personal_allowance"])
        self.assertEqual([(10.75, 2000), (35.75, 87440), (39.35, 10060)],
                         result["taxed"])
        self.assertEqual(35433.41, result["tax"])

    def test_b6(self):
        """Expected: 12570 - 5010 = 7560, and 215 + 23151.70 of tax."""
        result = estimate_dividend_tax([67260], 42760)
        self.assertEqual(7560, result["personal_allowance"])
        self.assertEqual(23366.7, result["tax"])

    def test_b7(self):
        """Expected: all 2000 covered, so no band is taxed."""
        result = estimate_dividend_tax([2000], 10000)
        self.assertEqual(2000, result["covered"])
        self.assertEqual([], result["taxed"])


if __name__ == "__main__":
    unittest.main()
