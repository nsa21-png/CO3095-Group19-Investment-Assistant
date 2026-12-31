"""Black-box testing, technique: boundary value analysis.

Tool: unittest. Functions under test: value_holding and
portfolio_performance (user story #15). Boundaries from the specification:
a price above 0 and finite, a value that must itself be finite, an average
cost of 0 (no gain percentage), money rounded to 2 decimal places, a total
value of 0 (all weights 0), and a portfolio of 0, 1 or 50 holdings.
"""

import unittest

from investment_assistant.portfolio import (
    MAX_HOLDINGS, Holding, Portfolio, portfolio_performance, value_holding)


def stock(quantity=1, cost=10.0, symbol="A", kind="stock"):
    """Return a holding."""
    return Holding(symbol, kind, quantity, cost)


def held(*holdings, **prices):
    """Return a portfolio with the holdings and prices (by symbol)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for holding in holdings:
        portfolio.holdings[holding.symbol] = holding
    portfolio.prices.update(prices)
    return portfolio


class PriceBoundaries(unittest.TestCase):
    """The edge between a usable price and one that is not."""

    def test_zero_price_is_not_used(self):
        row = value_holding(stock(), 0)
        self.assertEqual((False, 10.0, 0.0), (
            row["priced"], row["value"], row["gain"]))

    def test_smallest_positive_price_is_used(self):
        row = value_holding(stock(), 5e-324)
        self.assertTrue(row["priced"])
        self.assertEqual(0.0, row["value"])
        self.assertEqual(-10.0, row["gain"])
        self.assertEqual(-100.0, row["gain_percent"])

    def test_negative_price_is_not_used(self):
        self.assertFalse(value_holding(stock(), -0.01)["priced"])

    def test_largest_float_is_used_when_the_value_stays_finite(self):
        row = value_holding(stock(quantity=1), 1.7976931348623157e308)
        self.assertTrue(row["priced"])

    def test_value_that_overflows_is_not_used(self):
        row = value_holding(stock(quantity=2), 1.7976931348623157e308)
        self.assertFalse(row["priced"])
        self.assertEqual(20.0, row["value"])

    def test_infinity_is_not_used(self):
        self.assertFalse(value_holding(stock(), float("inf"))["priced"])

    def test_not_a_number_is_not_used(self):
        self.assertFalse(value_holding(stock(), float("nan"))["priced"])


class CostAndRoundingBoundaries(unittest.TestCase):
    """Average cost of 0 and the 2 decimal places."""

    def test_cost_of_zero_has_no_percentage(self):
        row = value_holding(stock(cost=0.0), 5)
        self.assertIsNone(row["gain_percent"])
        self.assertEqual(5.0, row["gain"])

    def test_smallest_cost_gives_a_percentage(self):
        row = value_holding(stock(quantity=1, cost=1e-9), 1)
        self.assertIsNotNone(row["gain_percent"])

    def test_values_round_to_2_decimal_places(self):
        self.assertEqual(0.0, value_holding(stock(), 0.004)["value"])
        self.assertEqual(0.01, value_holding(stock(), 0.006)["value"])
        self.assertEqual(0.01, value_holding(stock(), 0.0149)["value"])
        self.assertEqual(0.02, value_holding(stock(), 0.0151)["value"])

    def test_percentage_rounds_to_2_decimal_places(self):
        self.assertEqual(
            33.33, value_holding(stock(cost=3.0), 4.0)["gain_percent"])
        self.assertEqual(
            -33.33, value_holding(stock(cost=3.0), 2.0)["gain_percent"])

    def test_no_gain_and_a_gain_of_one_penny(self):
        self.assertEqual(0.0, value_holding(stock(), 10.0)["gain"])
        self.assertEqual(0.01, value_holding(stock(), 10.01)["gain"])
        self.assertEqual(-0.01, value_holding(stock(), 9.99)["gain"])


class PortfolioBoundaries(unittest.TestCase):
    """Number of holdings and the total value."""

    def test_zero_holdings_is_refused(self):
        self.assertEqual(
            ("EMPTY_PORTFOLIO", None), portfolio_performance(held()))

    def test_one_holding(self):
        code, report = portfolio_performance(held(stock(), A=12.0))
        self.assertEqual("OK", code)
        self.assertEqual(100.0, report["rows"][0]["weight"])

    def test_the_most_holdings_allowed(self):
        holdings = [stock(symbol="S%d" % index)
                    for index in range(MAX_HOLDINGS)]
        code, report = portfolio_performance(held(*holdings))
        self.assertEqual("OK", code)
        self.assertEqual(MAX_HOLDINGS, len(report["rows"]))
        self.assertEqual(500.0, report["value"])

    def test_total_value_of_zero_gives_zero_weights(self):
        code, report = portfolio_performance(held(stock(), A=5e-324))
        self.assertEqual(0.0, report["value"])
        self.assertEqual(0.0, report["rows"][0]["weight"])

    def test_total_value_of_one_penny_gives_a_weight_of_100(self):
        code, report = portfolio_performance(held(stock(), A=0.01))
        self.assertEqual(0.01, report["value"])
        self.assertEqual(100.0, report["rows"][0]["weight"])

    def test_total_cost_of_zero_has_no_percentage(self):
        code, report = portfolio_performance(held(stock(cost=0.0), A=5))
        self.assertIsNone(report["gain_percent"])
        self.assertEqual(5.0, report["gain"])

    def test_portfolio_that_is_none(self):
        self.assertEqual(
            ("NO_PORTFOLIO", None), portfolio_performance(None))


if __name__ == "__main__":
    unittest.main()
