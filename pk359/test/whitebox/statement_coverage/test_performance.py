"""White-box testing, technique: statement coverage (user story #15).

Tool: unittest, with coverage.py to measure. Functions under test:
value_holding and portfolio_performance. There is one test for each path
that reaches a statement the other tests do not (the cash price, the
unpriced price, each return, the loop that makes the rows, the best and
worst updates), so every statement of both functions runs at least once.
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


class ValueHoldingStatements(unittest.TestCase):
    def test_cash_is_worth_one_a_unit(self):
        row = value_holding(Holding("CASH", "cash", 5, 1.0), None)
        self.assertEqual((1.0, True, 5.0), (
            row["price"], row["priced"], row["value"]))

    def test_holding_with_no_price_is_valued_at_cost(self):
        row = value_holding(Holding("A", "stock", 2, 7.0), None)
        self.assertEqual((7.0, False, 14.0), (
            row["price"], row["priced"], row["value"]))

    def test_holding_with_a_price(self):
        row = value_holding(Holding("A", "stock", 2, 7.0), 9.0)
        self.assertEqual((9.0, True, 18.0, 4.0, 28.57), (
            row["price"], row["priced"], row["value"], row["gain"],
            row["gain_percent"]))

    def test_holding_with_no_cost_has_no_percentage(self):
        row = value_holding(Holding("A", "stock", 2, 0.0), 9.0)
        self.assertIsNone(row["gain_percent"])


class PortfolioPerformanceStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None), portfolio_performance(None))

    def test_no_holdings(self):
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None), portfolio_performance(make()))

    def test_a_full_report(self):
        portfolio = make(
            ("VUSA", "etf", 10, 10.0), ("AAPL", "stock", 2, 150.0),
            ("GILT", "bond", 5, 100.0), ("CASH", "cash", 50, 1.0),
            VUSA=12.0, AAPL=120.0)
        code, report = portfolio_performance(portfolio)
        self.assertEqual("OK", code)
        self.assertEqual(
            {"currency": "GBP", "cost": 950.0, "value": 910.0,
             "gain": -40.0, "gain_percent": -4.21, "best": "VUSA",
             "worst": "AAPL", "unpriced": ["GILT"]},
            {key: report[key] for key in (
                "currency", "cost", "value", "gain", "gain_percent", "best",
                "worst", "unpriced")})
        self.assertEqual(
            ["GILT", "AAPL", "VUSA", "CASH"],
            [row["symbol"] for row in report["rows"]])
        self.assertEqual(
            [54.95, 26.37, 13.19, 5.49],
            [row["weight"] for row in report["rows"]])

    def test_a_better_and_a_worse_holding_replace_best_and_worst(self):
        portfolio = make(
            ("B", "stock", 1, 10.0), ("A", "stock", 1, 10.0),
            ("C", "stock", 1, 10.0), B=30.0, A=20.0, C=5.0)
        _, report = portfolio_performance(portfolio)
        self.assertEqual(("B", "C"), (report["best"], report["worst"]))

    def test_total_value_of_zero_and_no_total_cost(self):
        portfolio = make(("A", "stock", 1, 0.0), A=5e-324)
        _, report = portfolio_performance(portfolio)
        self.assertEqual(0.0, report["rows"][0]["weight"])
        self.assertIsNone(report["gain_percent"])
        self.assertIsNone(report["best"])


if __name__ == "__main__":
    unittest.main()
