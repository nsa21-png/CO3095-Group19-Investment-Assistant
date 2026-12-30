"""NED-05 white-box tests: statement coverage.

Tools: unittest and coverage.py. The tests run every statement of
estimate_capital_gains_tax at least once.

A sale is (amount received, amount paid).
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

GAIN = (9000, 1000)
LOSS = (1000, 1500)


class TestStatementCoverage(unittest.TestCase):
    """The smallest set of tests that runs every statement."""

    def test_number_statement(self):
        """Runs the first raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "1 to 20 sales"):
            estimate_capital_gains_tax([], 0)

    def test_income_statement(self):
        """Runs the second raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Taxable income"):
            estimate_capital_gains_tax([GAIN], -1)

    def test_amount_statement(self):
        """Runs the third raise. Expected: its message."""
        with self.assertRaisesRegex(ValueError, "Sale amounts"):
            estimate_capital_gains_tax([(-1, 0)], 0)

    def test_gain_and_loss_at_basic_rate(self):
        """Expected: 8000 - 500 - 3000 = 4500, taxed at 18% = 810."""
        result = estimate_capital_gains_tax([GAIN, LOSS], 0)
        self.assertEqual(7500, result["net_gain"])
        self.assertEqual(810, result["tax"])
        self.assertEqual("basic rate", result["outcome"])

    def test_other_outcomes(self):
        """Expected: the outcome and tax for each remaining statement."""
        cases = [(LOSS, 0, "no gain", 0),
                 ((2000, 1000), 0, "within allowance", 0),
                 (GAIN, 60000, "higher rate", 1200),
                 (GAIN, 36700, "both rates", 1140)]
        for sale, income, outcome, tax in cases:
            with self.subTest(outcome=outcome):
                result = estimate_capital_gains_tax([sale], income)
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
