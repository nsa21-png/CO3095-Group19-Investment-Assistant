"""NED-06 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
estimate_dividend_tax at least once.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_error_statements(self):
        """Runs the three raise statements. Expected: their messages."""
        cases = [([], 0, "1 to 50 dividends"),
                 ([100], -1, "Other income"),
                 ([-1], 0, "Dividends cannot")]
        for dividends, income, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    estimate_dividend_tax(dividends, income)

    def test_full_allowance_and_covered_dividends(self):
        """Expected: 2000 covered, 500 untaxed and 2000 x 10.75%."""
        result = estimate_dividend_tax([4000, 500], 10570)
        self.assertEqual(2000, result["covered"])
        self.assertEqual([(10.75, 2000)], result["taxed"])
        self.assertEqual(215, result["tax"])

    def test_reduced_and_lost_allowance(self):
        """Expected: 7320 left at 110500 of income, 0 at 132500."""
        for income, allowance in [(108000, 7320), (130000, 0)]:
            with self.subTest(income=income):
                result = estimate_dividend_tax([2500], income)
                self.assertEqual(allowance, result["personal_allowance"])


if __name__ == "__main__":
    unittest.main()
