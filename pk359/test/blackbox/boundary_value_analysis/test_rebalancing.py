"""Black-box tests: boundary value analysis (user story #18).

Tool: unittest. The tests try the values on each side of every limit of
suggest_rebalancing, and the value on the limit itself:
  the smallest trade  from 0 to MAX_AMOUNT   -0.01, 0, 0.01, MAX_AMOUNT,
                                             MAX_AMOUNT + 1
  a trade against     the trade is kept when it is at least the
  the smallest trade  smallest trade         99.99, 100 and 100.01
  the allowed gap     from 0 to 50           -0.01, 0, 0.01, 49.99, 50,
                                             50.01
  a gap in a row      the same as the        gap = allowed gap means no
                      allowed gap            trade, 0.01 more means a trade
  a trade of nothing  rounds to 0.00         0.00005 is left out, 0.01 is
                                             kept
  the number of       0, 1, 2 and 6          one for each type that is off
  trades                                     target
"""

import math
import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, MAX_AMOUNT, Holding, Portfolio, suggest_rebalancing)


def make(*rows):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def main_portfolio():
    """Stock 600, bond 300 and cash 100 (1,000 in all)."""
    return make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                ("CASH", "cash", 100, None))


TARGETS = {"stock": 50, "bond": 30, "cash": 20}


def types_traded(report):
    """Return the asset types of the trades, in order."""
    return [trade["asset_type"] for trade in report["trades"]]


class SmallestTradeBoundaries(unittest.TestCase):
    """The smallest trade is a number from 0 to MAX_AMOUNT."""

    def test_values_on_and_next_to_the_lower_limit(self):
        for value, code in [(-0.01, "MIN_TRADE_INVALID"), (0, "OK"),
                            (0.01, "OK")]:
            with self.subTest(value=value):
                result = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, value)
                self.assertEqual(code, result[0])

    def test_values_on_and_next_to_the_upper_limit(self):
        for value, code in [(MAX_AMOUNT - 1, "OK"), (MAX_AMOUNT, "OK"),
                            (MAX_AMOUNT + 1, "MIN_TRADE_INVALID"),
                            (float(MAX_AMOUNT) * 2, "MIN_TRADE_INVALID")]:
            with self.subTest(value=value):
                result = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, value)
                self.assertEqual(code, result[0])

    def test_a_value_that_is_not_finite_is_refused(self):
        for value in (math.inf, -math.inf, math.nan):
            with self.subTest(value=value):
                result = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, value)
                self.assertEqual(("MIN_TRADE_INVALID", None), result)

    def test_the_limits_are_kept_as_floats(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 0)
        self.assertEqual(0.0, report["min_trade"])
        self.assertIsInstance(report["min_trade"], float)
        _, report = suggest_rebalancing(
            main_portfolio(), TARGETS, 0, MAX_AMOUNT)
        self.assertEqual(float(MAX_AMOUNT), report["min_trade"])
        self.assertIsInstance(report["min_trade"], float)


class TradeAgainstSmallestTradeBoundaries(unittest.TestCase):
    """A trade is kept when its amount is at least the smallest trade.

    The main portfolio needs a sale of 100.00 of stock and a purchase of
    100.00 of cash.
    """

    def test_smallest_trades_on_and_next_to_the_amount(self):
        for smallest, count in [(99.99, 2), (100, 2), (100.01, 0)]:
            with self.subTest(smallest=smallest):
                _, report = suggest_rebalancing(
                    main_portfolio(), TARGETS, 0, smallest)
                self.assertEqual(count, len(report["trades"]))

    def test_no_trade_left_means_balanced(self):
        _, report = suggest_rebalancing(
            main_portfolio(), TARGETS, 0, 100.01)
        self.assertTrue(report["balanced"])
        self.assertEqual([], report["trades"])
        self.assertEqual(0.0, report["sell_total"])
        self.assertEqual(0.0, report["buy_total"])
        self.assertEqual(0.0, report["net_cash"])

    def test_a_small_trade_can_be_left_out_and_a_big_one_kept(self):
        portfolio = make(("AAA", "stock", 55, 10), ("BBB", "bond", 30, 10),
                         ("CASH", "cash", 150, None))
        targets = {"stock": 50, "bond": 30, "cash": 20}
        # stock 550 -> 500 (sell 50), bond 300 -> 300, cash 150 -> 200
        _, report = suggest_rebalancing(portfolio, targets, 0, 50)
        self.assertEqual(["stock", "cash"], types_traded(report))
        _, report = suggest_rebalancing(portfolio, targets, 0, 50.01)
        self.assertEqual([], types_traded(report))


class AllowedGapBoundaries(unittest.TestCase):
    """The allowed gap is a number from 0 to 50."""

    def test_values_on_and_next_to_the_lower_limit(self):
        for value, code in [(-0.01, "TOLERANCE_INVALID"), (0, "OK"),
                            (0.01, "OK")]:
            with self.subTest(value=value):
                result = suggest_rebalancing(
                    main_portfolio(), TARGETS, value)
                self.assertEqual(code, result[0])

    def test_values_on_and_next_to_the_upper_limit(self):
        for value, code in [(49.99, "OK"), (50, "OK"),
                            (50.01, "TOLERANCE_INVALID")]:
            with self.subTest(value=value):
                result = suggest_rebalancing(
                    main_portfolio(), TARGETS, value)
                self.assertEqual(code, result[0])

    def test_the_default_gap_is_zero(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual(0.0, report["tolerance"])
        self.assertIsInstance(report["tolerance"], float)
        self.assertEqual(2, len(report["trades"]))

    def test_a_gap_in_a_row_equal_to_the_allowed_gap_has_no_trade(self):
        # stock is 10 points over its target and cash is 10 under
        for gap, count in [(9.99, 2), (10, 0), (10.01, 0)]:
            with self.subTest(gap=gap):
                _, report = suggest_rebalancing(
                    main_portfolio(), TARGETS, gap)
                self.assertEqual(count, len(report["trades"]))


class TradeOfNothingBoundaries(unittest.TestCase):
    """A trade that rounds to 0.00 is left out."""

    def test_a_tiny_gap_on_a_tiny_portfolio_gives_no_trade(self):
        portfolio = make(("AAA", "stock", 1, 0.5))
        targets = {"stock": 99.99, "cash": 0.01}
        code, report = suggest_rebalancing(portfolio, targets)
        self.assertEqual("OK", code)
        self.assertTrue(report["balanced"])
        self.assertEqual([], report["trades"])

    def test_the_same_gap_on_a_bigger_portfolio_gives_trades(self):
        portfolio = make(("AAA", "stock", 1, 5000))
        targets = {"stock": 99.99, "cash": 0.01}
        _, report = suggest_rebalancing(portfolio, targets)
        self.assertEqual(["stock", "cash"], types_traded(report))
        self.assertEqual([0.5, 0.5],
                         [trade["amount"] for trade in report["trades"]])

    def test_the_smallest_amount_that_is_kept_is_one_penny(self):
        targets = {"stock": 99.99, "cash": 0.01}
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 40)), targets)
        self.assertEqual([], report["trades"])
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 100)), targets)
        self.assertEqual([0.01, 0.01],
                         [trade["amount"] for trade in report["trades"]])


class NumberOfTradesBoundaries(unittest.TestCase):
    """The number of trades is 0, 1, 2 or one for each of the 6 types."""

    def test_no_trade_when_every_type_is_on_target(self):
        _, report = suggest_rebalancing(
            main_portfolio(), {"stock": 60, "bond": 30, "cash": 10})
        self.assertEqual([], report["trades"])
        self.assertTrue(report["balanced"])

    def test_no_trade_when_one_type_is_the_whole_portfolio(self):
        portfolio = make(("AAA", "stock", 1, 100))
        _, report = suggest_rebalancing(portfolio, {"stock": 100})
        self.assertEqual([], report["trades"])

    def test_one_trade_when_only_one_type_is_outside_the_gap(self):
        # stock is 6 points over its target, bond and cash are 3 under
        targets = {"stock": 54, "bond": 33, "cash": 13}
        _, report = suggest_rebalancing(main_portfolio(), targets, 5)
        self.assertEqual(["stock"], types_traded(report))
        self.assertEqual(60.0, report["sell_total"])
        self.assertEqual(0.0, report["buy_total"])
        self.assertEqual(-60.0, report["net_cash"])

    def test_two_trades(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual(["stock", "cash"], types_traded(report))

    def test_one_trade_for_each_of_the_six_types(self):
        rows = [("S", "stock", 1, 100), ("E", "etf", 1, 100),
                ("F", "fund", 1, 100), ("B", "bond", 1, 100),
                ("C", "cash", 100, None), ("X", "crypto", 1, 100)]
        portfolio = make(*rows)        # 600 in all, 100 of each
        targets = {"stock": 30, "etf": 10, "fund": 20, "bond": 15,
                   "cash": 5, "crypto": 20}
        _, report = suggest_rebalancing(portfolio, targets)
        self.assertEqual(6, len(report["trades"]))
        self.assertEqual(set(ASSET_TYPES), set(types_traded(report)))
        self.assertEqual(report["sell_total"], report["buy_total"])


if __name__ == "__main__":
    unittest.main()
