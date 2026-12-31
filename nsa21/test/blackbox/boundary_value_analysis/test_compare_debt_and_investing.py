"""NED-08 black-box tests: boundary value analysis.

Tool: unittest. Each range is tested at its ends and just above and below
them, as taught in Lecture 7.

Input or output            Boundary   Below     At      Above
debt                       0          -0.01     0       0.01
debt interest, lowest      0          -0.01     0       0.01
debt interest, highest     100        99.99     100     100.01
normal payment             0          -0.01     0       0.01
spare money                0          -0.01     0       0.01
growth, lowest             -100       -100.01   -100    -99.99
growth, highest            100        99.99     100     100.01
years, lowest              1          0         1       2
years, highest             60         59        60      61
debt paid in month 12      1200       1199.99   1200    1200.01
difference, pay off debt   1          0.99      1       1.01
difference, invest         1          0.99      1       1.01
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing


class TestBoundaryValueAnalysis(unittest.TestCase):
    """Tests on, just below and just above every limit."""

    def assert_limits(self, position, refused, accepted):
        """Try values for one input, with the others kept valid."""
        for value in refused + accepted:
            inputs = [500, 5, 50, 50, 5, 1]
            inputs[position] = value
            with self.subTest(position=position, value=value):
                if value in refused:
                    self.assertRaises(
                        ValueError, compare_debt_and_investing, *inputs)
                else:
                    self.assertIn(
                        compare_debt_and_investing(*inputs)["advice"],
                        ("pay off debt", "invest", "no difference"))

    def test_amounts(self):
        """Expected: debt and spare above 0, payment from 0."""
        self.assert_limits(0, [-0.01, 0], [0.01])
        self.assert_limits(2, [-0.01], [0, 0.01])
        self.assert_limits(3, [-0.01, 0], [0.01])

    def test_rates(self):
        """Expected: interest from 0 to 100, growth above -100 to 100."""
        self.assert_limits(1, [-0.01, 100.01], [0, 0.01, 99.99, 100])
        self.assert_limits(4, [-100.01, -100, 100.01], [-99.99, 99.99, 100])

    def test_years(self):
        """Expected: 1 to 60 accepted."""
        self.assert_limits(5, [0, 61], [1, 2, 59, 60])

    def test_last_payment(self):
        """12 payments of 100. Expected: 0.01 more is not cleared."""
        for debt, month in [(1199.99, 12), (1200, 12), (1200.01, None)]:
            with self.subTest(debt=debt):
                result = compare_debt_and_investing(debt, 0, 100, 50, 0, 1)
                self.assertEqual(month, result["invest_first_cleared"])

    def test_small_difference(self):
        """Expected: no difference below 1, then advice from 1."""
        cases = [(10, 1.8, 0, 0.99, "no difference"),
                 (10, 1.81, 0, 1, "pay off debt"),
                 (10, 1.83, 0, 1.01, "pay off debt"),
                 (0, 1.83, 10, 0.99, "no difference"),
                 (0, 1.85, 10, 1, "invest"),
                 (0, 1.86, 10, 1.01, "invest")]
        for debt_rate, spare, growth, difference, advice in cases:
            with self.subTest(difference=difference, advice=advice):
                result = compare_debt_and_investing(
                    1000, debt_rate, 0, spare, growth, 1)
                self.assertEqual(difference, result["difference"])
                self.assertEqual(advice, result["advice"])


if __name__ == "__main__":
    unittest.main()
