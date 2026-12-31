"""NED-05 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7. A sale is (amount received, amount paid).

Input or output              Boundary  Below      At       Above
number of sales              1         0          1        2
number of sales              20        19         20       21
taxable income               0         -0.01      0        0.01
amount received              0         -0.01      0        0.01
amount paid                  0         -0.01      0        0.01
net gain                     0         -0.01      0        0.01
net gain, tax-free allowance 3000      2999.99    3000     3001
taxable income, basic band   37700     37600      37700    37800
gain that fills the band     10700     10600      10700    10800
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_rejected(self, sales, income):
        """Check that the inputs raise ValueError."""
        with self.assertRaises(ValueError):
            estimate_capital_gains_tax(sales, income)

    def assert_result(self, received, paid, income, outcome, tax):
        """Check the outcome and tax for one sale."""
        result = estimate_capital_gains_tax([(received, paid)], income)
        self.assertEqual(outcome, result["outcome"])
        self.assertAlmostEqual(tax, result["tax"], places=2)

    def test_number_of_sales(self):
        """Expected: ValueError for 0 and 21, accepted from 1 to 20."""
        for number in (0, 21):
            with self.subTest(number=number):
                self.assert_rejected([(110, 100)] * number, 0)
        for number in (1, 2, 19, 20):
            with self.subTest(number=number):
                result = estimate_capital_gains_tax(
                    [(110, 100)] * number, 0)
                self.assertEqual(10 * number, result["net_gain"])

    def test_income_limit(self):
        """Expected: ValueError below 0, then 1000 x 18% = 180."""
        self.assert_rejected([(5000, 1000)], -0.01)
        for income in (0, 0.01):
            with self.subTest(income=income):
                self.assert_result(5000, 1000, income, "basic rate", 180)

    def test_amount_limits(self):
        """Expected: ValueError below 0, accepted from 0."""
        self.assert_rejected([(-0.01, 100)], 0)
        self.assert_rejected([(100, -0.01)], 0)
        for amount in (0, 0.01):
            with self.subTest(amount=amount):
                self.assert_result(amount, 100, 0, "no gain", 0)
                self.assert_result(100, amount, 0, "within allowance", 0)

    def test_net_gain_limit(self):
        """Expected: no gain up to 0, within the allowance above it."""
        self.assert_result(99.99, 100, 0, "no gain", 0)
        self.assert_result(100, 100, 0, "no gain", 0)
        self.assert_result(100.01, 100, 0, "within allowance", 0)

    def test_allowance_limit(self):
        """Expected: no tax up to 3000, then 1 x 18% = 0.18."""
        self.assert_result(3999.99, 1000, 0, "within allowance", 0)
        self.assert_result(4000, 1000, 0, "within allowance", 0)
        self.assert_result(4001, 1000, 0, "basic rate", 0.18)

    def test_income_reaches_the_basic_band(self):
        """The taxable gain is 1000.

        Expected: 100 x 18% + 900 x 24% = 234, then 1000 x 24% = 240.
        """
        self.assert_result(5000, 1000, 37600, "both rates", 234)
        self.assert_result(5000, 1000, 37700, "higher rate", 240)
        self.assert_result(5000, 1000, 37800, "higher rate", 240)

    def test_gain_fills_the_basic_band(self):
        """With an income of 30000 there is 7700 of the band left.

        Expected: 7600 x 18% = 1368, 7700 x 18% = 1386, then 100 more at
        24% = 1410.
        """
        self.assert_result(10600, 0, 30000, "basic rate", 1368)
        self.assert_result(10700, 0, 30000, "basic rate", 1386)
        self.assert_result(10800, 0, 30000, "both rates", 1410)


if __name__ == "__main__":
    unittest.main()
