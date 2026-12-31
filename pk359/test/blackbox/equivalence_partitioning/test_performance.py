"""Black-box testing, technique: equivalence partitioning.

Tool: unittest. Functions under test: value_holding and
portfolio_performance (user story #15). One test for each class.

Input            Class                                  Valid?   Expected
portfolio        None                                   invalid  NO_PORTFOLIO
portfolio        no holdings                            invalid  EMPTY_PORT.
portfolio        one or more holdings                   valid    OK, report
asset type       cash                                   valid    worth 1 a unit
asset type       any other                              valid    price x units
price            not given (None)                       valid    valued at cost
price            usable (finite, above 0)               valid    price x units
price            not a number (text, bool)              valid    at cost
price            0 or less                              valid    valued at cost
price            makes the value overflow               valid    valued at cost
market           above the cost                         valid    gain above 0
market           below the cost                         valid    loss
market           equal to the cost                      valid    gain of 0
cost             above 0                                valid    a percentage
cost             0                                      valid    no percentage
rows             in any order                           valid    largest first
rows             equal values                           valid    by symbol
best and worst   priced, not cash, with a percent      valid    symbols
best and worst   none eligible                          valid    None
unpriced         holdings with no usable price          valid    sorted symbols
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, portfolio_performance, value_holding)


def make(*holdings, **prices):
    """Return a portfolio of (symbol, type, quantity, cost) tuples."""
    portfolio = Portfolio("Growth", "ISA", "GBP")
    for symbol, kind, quantity, cost in holdings:
        portfolio.holdings[symbol] = Holding(symbol, kind, quantity, cost)
    portfolio.prices.update(prices)
    return portfolio


VUSA = ("VUSA", "etf", 10, 10.0)
AAPL = ("AAPL", "stock", 2, 150.0)
GILT = ("GILT", "bond", 5, 100.0)
CASH = ("CASH", "cash", 50, 1.0)


class ValueHoldingClasses(unittest.TestCase):
    def holding(self, kind="stock", cost=10.0):
        return Holding("X", kind, 4, cost)

    def test_cash_is_worth_one_a_unit(self):
        row = value_holding(self.holding("cash", 1.0), 99)
        self.assertEqual((1.0, True, 4.0, 0.0), (
            row["price"], row["priced"], row["value"], row["gain"]))

    def test_other_asset_is_price_times_units(self):
        row = value_holding(self.holding(), 12.5)
        self.assertEqual((12.5, True, 40.0, 50.0), (
            row["price"], row["priced"], row["cost"], row["value"]))

    def test_price_not_given_is_valued_at_cost(self):
        row = value_holding(self.holding(), None)
        self.assertEqual((10.0, False, 40.0, 0.0, 0.0), (
            row["price"], row["priced"], row["value"], row["gain"],
            row["gain_percent"]))

    def test_price_not_a_number_is_valued_at_cost(self):
        for price in ("12", True, [], {}):
            with self.subTest(price=price):
                row = value_holding(self.holding(), price)
                self.assertFalse(row["priced"])
                self.assertEqual(40.0, row["value"])

    def test_price_of_zero_or_less_is_valued_at_cost(self):
        for price in (0, -1, -0.5):
            with self.subTest(price=price):
                self.assertFalse(value_holding(self.holding(), price)[
                    "priced"])

    def test_price_that_makes_the_value_overflow(self):
        self.assertFalse(value_holding(self.holding(), 1e308)["priced"])

    def test_market_above_equal_and_below_the_cost(self):
        above = value_holding(self.holding(), 15.0)
        equal = value_holding(self.holding(), 10.0)
        below = value_holding(self.holding(), 5.0)
        self.assertEqual((20.0, 50.0), (above["gain"], above["gain_percent"]))
        self.assertEqual((0.0, 0.0), (equal["gain"], equal["gain_percent"]))
        self.assertEqual(
            (-20.0, -50.0), (below["gain"], below["gain_percent"]))

    def test_cost_of_zero_has_no_percentage(self):
        row = value_holding(self.holding(cost=0.0), 5)
        self.assertEqual((0.0, 20.0, None), (
            row["cost"], row["gain"], row["gain_percent"]))


class PortfolioPerformanceClasses(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None), portfolio_performance(None))

    def test_no_holdings(self):
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None), portfolio_performance(make()))

    def test_a_portfolio_with_holdings(self):
        code, report = portfolio_performance(
            make(VUSA, AAPL, CASH, VUSA=12.0, AAPL=120.0))
        self.assertEqual("OK", code)
        self.assertEqual("GBP", report["currency"])
        self.assertEqual(450.0, report["cost"])
        self.assertEqual(410.0, report["value"])
        self.assertEqual(-40.0, report["gain"])
        self.assertEqual(-8.89, report["gain_percent"])

    def test_rows_are_largest_value_first(self):
        _, report = portfolio_performance(
            make(VUSA, AAPL, CASH, VUSA=12.0, AAPL=120.0))
        self.assertEqual(
            ["AAPL", "VUSA", "CASH"], [r["symbol"] for r in report["rows"]])
        self.assertEqual(
            [240.0, 120.0, 50.0], [r["value"] for r in report["rows"]])

    def test_weights_are_percentages_of_the_total_value(self):
        _, report = portfolio_performance(
            make(VUSA, AAPL, CASH, VUSA=12.0, AAPL=120.0))
        self.assertEqual(
            [58.54, 29.27, 12.2], [r["weight"] for r in report["rows"]])

    def test_equal_values_go_by_symbol(self):
        _, report = portfolio_performance(
            make(("ZED", "stock", 1, 5.0), ("ABE", "stock", 1, 5.0)))
        self.assertEqual(
            ["ABE", "ZED"], [r["symbol"] for r in report["rows"]])

    def test_best_and_worst_are_priced_holdings_that_are_not_cash(self):
        _, report = portfolio_performance(
            make(VUSA, AAPL, GILT, CASH, VUSA=12.0, AAPL=120.0, GILT=110.0))
        self.assertEqual("VUSA", report["best"])
        self.assertEqual("AAPL", report["worst"])

    def test_best_and_worst_are_none_when_none_is_eligible(self):
        for holdings in ([CASH], [VUSA], [VUSA, CASH]):
            with self.subTest(holdings=holdings):
                _, report = portfolio_performance(make(*holdings))
                self.assertIsNone(report["best"])
                self.assertIsNone(report["worst"])

    def test_one_priced_holding_is_both_best_and_worst(self):
        _, report = portfolio_performance(make(VUSA, VUSA=11.0))
        self.assertEqual(("VUSA", "VUSA"), (report["best"], report["worst"]))

    def test_unpriced_symbols_are_listed_in_order(self):
        _, report = portfolio_performance(make(VUSA, GILT, AAPL, AAPL=1.0))
        self.assertEqual(["GILT", "VUSA"], report["unpriced"])
        cash_only = portfolio_performance(make(CASH))[1]
        self.assertEqual([], cash_only["unpriced"])

    def test_the_portfolio_is_not_changed(self):
        portfolio = make(VUSA, CASH, VUSA=12.0)
        before = (dict(portfolio.holdings), dict(portfolio.prices))
        portfolio_performance(portfolio)
        self.assertEqual(before, (portfolio.holdings, portfolio.prices))


if __name__ == "__main__":
    unittest.main()
