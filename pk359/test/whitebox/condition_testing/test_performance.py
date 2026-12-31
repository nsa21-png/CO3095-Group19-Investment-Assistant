"""White-box tests: condition testing (user story #15).

Tool: unittest. Every single condition in value_holding and
portfolio_performance is made true and false, including each part of the
combined decisions and the two "x if condition else y" lines. A part after
"and" or "or" is only reached when the part before it lets the function go
on. The check was run with a script that instruments the source and
records every outcome of every condition (the "if" and "elif" lines).

value_holding
  C1  the asset is cash                       C2  price is not finite
  C3  price is 0 or less                      C4  quantity x price is not
  C5  the cost is above 0                         finite
portfolio_performance
  C6  portfolio is None                       C7  the holdings are empty
  C8  the total value is above 0              C9  the row is not priced
  C10 the asset is not cash                   C11 the row has a percentage
  C12 there is no best yet                    C13 the row beats the best
  C14 there is no worst yet                   C15 the row is below the worst
  C16 the total cost is above 0               C17 there is a best row
  C18 there is a worst row
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, portfolio_performance, value_holding)


def make(*holdings, **prices):
    """Return a portfolio of (symbol, type, quantity, cost) tuples."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, kind, quantity, cost in holdings:
        portfolio.holdings[symbol] = Holding(symbol, kind, quantity, cost)
    portfolio.prices.update(prices)
    return portfolio


def row(price, kind="stock", quantity=2, cost=10.0):
    """Return the value_holding row for a holding."""
    return value_holding(Holding("A", kind, quantity, cost), price)


class TestValueHolding(unittest.TestCase):
    def test_c1_true(self):
        self.assertEqual(1.0, row(5, kind="cash")["price"])

    def test_c1_false_c2_true(self):
        self.assertFalse(row(None)["priced"])

    def test_c2_false_c3_true(self):
        self.assertFalse(row(0)["priced"])

    def test_c3_false_c4_true(self):
        self.assertFalse(row(1e308)["priced"])

    def test_c4_false(self):
        self.assertTrue(row(5)["priced"])

    def test_c5_true(self):
        self.assertEqual(-50.0, row(5)["gain_percent"])

    def test_c5_false(self):
        self.assertIsNone(row(5, cost=0.0)["gain_percent"])


class TestPortfolioPerformance(unittest.TestCase):
    def report(self, *holdings, **prices):
        return portfolio_performance(make(*holdings, **prices))[1]

    def test_c6_true(self):
        self.assertEqual(
            "NO_PORTFOLIO", portfolio_performance(None)[0])

    def test_c6_false_c7_true(self):
        self.assertEqual("EMPTY_PORTFOLIO", portfolio_performance(make())[0])

    def test_c7_false_c8_true(self):
        self.assertEqual(
            100.0, self.report(("A", "stock", 1, 5.0))["rows"][0]["weight"])

    def test_c8_false(self):
        report = self.report(("A", "stock", 1, 5.0), A=5e-324)
        self.assertEqual(0.0, report["rows"][0]["weight"])

    def test_c9_true_and_c9_false_c10_true_c11_true(self):
        report = self.report(
            ("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0), A=20.0)
        self.assertEqual(["B"], report["unpriced"])
        self.assertEqual("A", report["best"])

    def test_c10_false(self):
        report = self.report(("CASH", "cash", 5, 1.0), ("A", "stock", 1, 9.0),
                             A=9.0)
        self.assertEqual("A", report["best"])

    def test_c11_false(self):
        report = self.report(("A", "stock", 1, 0.0), A=9.0)
        self.assertIsNone(report["best"])

    def test_c12_true_c13_not_reached(self):
        report = self.report(("A", "stock", 1, 10.0), A=11.0)
        self.assertEqual("A", report["best"])

    def test_c12_false_c13_true_c14_false_c15_true(self):
        report = self.report(
            ("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0), B=30.0, A=20.0)
        self.assertEqual(("B", "A"), (report["best"], report["worst"]))
        report = self.report(
            ("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0), B=20.0, A=11.0)
        self.assertEqual(("B", "A"), (report["best"], report["worst"]))

    def test_c13_false_c15_false(self):
        report = self.report(
            ("X", "stock", 1, 30.0), ("Y", "stock", 1, 10.0),
            ("Z", "stock", 1, 20.0), X=30.0, Y=20.0, Z=10.0)
        self.assertEqual(("Y", "Z"), (report["best"], report["worst"]))

    def test_c14_true(self):
        report = self.report(("A", "stock", 1, 10.0), A=9.0)
        self.assertEqual("A", report["worst"])

    def test_c16_true_and_c17_c18_true(self):
        report = self.report(("A", "stock", 1, 10.0), A=9.0)
        self.assertEqual(-10.0, report["gain_percent"])
        self.assertEqual(("A", "A"), (report["best"], report["worst"]))

    def test_c16_false(self):
        self.assertIsNone(
            self.report(("A", "stock", 1, 0.0), A=9.0)["gain_percent"])

    def test_c17_false_c18_false(self):
        report = self.report(("A", "stock", 1, 10.0))
        self.assertEqual((None, None), (report["best"], report["worst"]))


if __name__ == "__main__":
    unittest.main()
