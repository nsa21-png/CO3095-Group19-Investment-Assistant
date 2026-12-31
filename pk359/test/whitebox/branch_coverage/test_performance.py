"""White-box tests: branch coverage (user story #15).

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: value_holding and portfolio_performance. Every decision, including
the two "x if condition else y" decisions and the loops, is made true and
false at least once. Each case below is one test.

value_holding
  D1  the asset is cash                         T: A1     F: A2
  D2  the price is not usable                   T: A2     F: A3
  D3  the cost is above 0                       T: A3     F: A4
portfolio_performance
  D4  portfolio is None                         T: B1     F: B2
  D5  the portfolio has no holdings             T: B2     F: B3
  D6  (loop) there is another row               T: B3     F: B3
  D7  the total value is above 0                T: B3     F: B4
  D8  the row is not priced                     T: B3     F: B4
  D9  the row is not cash and has a percentage  T: B3     F: B5
  D10 there is no best yet, or this row beats it   T: B3  F: B6
  D11 there is no worst yet, or this row is below  T: B3  F: B6
  D12 the total cost is above 0                 T: B3     F: B7
  D13 there is a best row                       T: B3     F: B8
  D14 there is a worst row                      T: B3     F: B8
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


STOCK = ("A", "stock", 2, 10.0)


class TestValueHolding(unittest.TestCase):
    def test_a1_cash(self):
        """D1 true."""
        row = value_holding(Holding("CASH", "cash", 3, 1.0), 50)
        self.assertEqual((1.0, True), (row["price"], row["priced"]))

    def test_a2_price_not_usable(self):
        """D1 false, D2 true."""
        row = value_holding(Holding("A", "stock", 2, 10.0), "x")
        self.assertEqual((10.0, False), (row["price"], row["priced"]))

    def test_a3_price_usable_and_cost_above_zero(self):
        """D2 false, D3 true."""
        row = value_holding(Holding("A", "stock", 2, 10.0), 15)
        self.assertEqual(50.0, row["gain_percent"])

    def test_a4_cost_of_zero(self):
        """D3 false."""
        row = value_holding(Holding("A", "stock", 2, 0.0), 15)
        self.assertIsNone(row["gain_percent"])


class TestPortfolioPerformance(unittest.TestCase):
    def test_b1_no_portfolio(self):
        """D4 true."""
        self.assertEqual(
            ("NO_PORTFOLIO", None), portfolio_performance(None))

    def test_b2_no_holdings(self):
        """D4 false, D5 true."""
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None), portfolio_performance(make()))

    def test_b3_rows_best_and_worst(self):
        """D5 false; D6 true and false; D7 true; D8 true and false; D9 true;
        D10 true and false; D11 true and false; D12, D13, D14 true."""
        portfolio = make(
            ("A", "stock", 1, 10.0), ("B", "stock", 1, 10.0),
            ("C", "stock", 1, 10.0), ("D", "stock", 1, 10.0),
            A=20.0, B=15.0, C=5.0)
        _, report = portfolio_performance(portfolio)
        self.assertEqual(("A", "C"), (report["best"], report["worst"]))
        self.assertEqual(["D"], report["unpriced"])
        self.assertEqual(
            [100.0, 50.0, 0.0, -50.0],
            [row["gain_percent"] for row in report["rows"]])

    def test_b4_value_of_zero(self):
        """D7 false."""
        _, report = portfolio_performance(make(("A", "stock", 1, 10.0),
                                               A=5e-324))
        self.assertEqual(0.0, report["rows"][0]["weight"])

    def test_b5_cash_and_a_cost_of_zero_are_not_best_or_worst(self):
        """D9 false (cash, then no percentage)."""
        _, report = portfolio_performance(
            make(("CASH", "cash", 5, 1.0), ("A", "stock", 1, 0.0), A=3.0))
        self.assertEqual((None, None), (report["best"], report["worst"]))

    def test_b6_a_row_that_does_not_beat_best_or_worst(self):
        """D10 false (Z is below the best) and D11 false (Y is above the
        worst). The rows run X, Y, Z by value."""
        _, report = portfolio_performance(
            make(("X", "stock", 1, 30.0), ("Y", "stock", 1, 10.0),
                 ("Z", "stock", 1, 20.0), X=30.0, Y=20.0, Z=10.0))
        self.assertEqual(("Y", "Z"), (report["best"], report["worst"]))

    def test_b7_total_cost_of_zero(self):
        """D12 false."""
        _, report = portfolio_performance(make(("A", "stock", 1, 0.0), A=3.0))
        self.assertIsNone(report["gain_percent"])

    def test_b8_no_best_and_no_worst(self):
        """D13 false and D14 false."""
        _, report = portfolio_performance(make(("A", "stock", 1, 10.0)))
        self.assertEqual((None, None), (report["best"], report["worst"]))


if __name__ == "__main__":
    unittest.main()
