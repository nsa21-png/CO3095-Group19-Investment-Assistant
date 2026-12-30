"""NED-05 white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision is taken both
ways.

Decision                       True test       False test
B1  1 to 20 sales broken       test_b1         test_b5
B2  taxable_income < 0         test_b2         test_b5
B3  sales loop                 every test      loop exit, same test
B4  an amount is negative      test_b4         test_b5
B5  received > paid            test_b5         test_b5
B6  net_gain <= 0              test_b6         test_b7
B7  taxable_gain == 0          test_b7         test_b5
B8  higher_part == 0           test_b5         test_b9
B9  basic_part == 0            test_b9         test_b9
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax


class TestBranchCoverage(unittest.TestCase):
    """Takes every branch at least once."""

    def test_b1(self):
        """Expected: ValueError."""
        self.assertRaises(ValueError, estimate_capital_gains_tax, [], 100)

    def test_b2(self):
        """Expected: ValueError."""
        self.assertRaises(
            ValueError, estimate_capital_gains_tax, [(500, 400)], -100)

    def test_b4(self):
        """Expected: ValueError."""
        self.assertRaises(
            ValueError, estimate_capital_gains_tax, [(500, -400)], 100)

    def test_b5(self):
        """A gain of 6000 and a loss of 1000. Expected: 2000 x 18%."""
        result = estimate_capital_gains_tax(
            [(7000, 1000), (1000, 2000)], 100)
        self.assertEqual(6000, result["gains"])
        self.assertEqual(1000, result["losses"])
        self.assertEqual(360, result["tax"])
        self.assertEqual("basic rate", result["outcome"])

    def test_b6(self):
        """Expected: an overall loss of 1000 and the full allowance."""
        result = estimate_capital_gains_tax([(1000, 2000)], 100)
        self.assertEqual(-1000, result["net_gain"])
        self.assertEqual(3000, result["allowance_left"])
        self.assertEqual("no gain", result["outcome"])

    def test_b7(self):
        """Expected: 500 of the allowance left and no tax."""
        result = estimate_capital_gains_tax([(3500, 1000)], 100)
        self.assertEqual(500, result["allowance_left"])
        self.assertEqual("within allowance", result["outcome"])

    def test_b9(self):
        """The taxable gain is 2000. Expected: 480, then 420."""
        for income, tax, outcome in [(37700, 480, "higher rate"),
                                     (36700, 420, "both rates")]:
            with self.subTest(income=income):
                result = estimate_capital_gains_tax([(6000, 1000)], income)
                self.assertEqual(tax, result["tax"])
                self.assertEqual(outcome, result["outcome"])


if __name__ == "__main__":
    unittest.main()
