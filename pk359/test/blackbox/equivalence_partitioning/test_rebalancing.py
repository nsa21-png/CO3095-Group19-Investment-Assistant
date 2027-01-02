"""Black-box tests: equivalence partitioning (user story #18).

Tool: unittest. One or more tests for each class of input of
suggest_rebalancing.

Portfolio       none | no holdings | holdings worth nothing | priced |
                partly priced (valued at cost) | cash only | USD
Targets         an error code of check_targets (none, wrong type, two of a
                type, bad value, wrong total) | good targets
Allowed gap     a number from 0 to 50 | not a number | a boolean |
                below 0 | above 50
Smallest trade  a number from 0 to MAX_AMOUNT | not a number | a boolean
                | below 0 | above MAX_AMOUNT
A type          over its target (sell) | under its target (buy) | within
                the gap (no trade) | held without a target (sell it all)
                | targeted but not held (buy)
A trade         kept | smaller than the smallest trade | rounds to nothing
The report      order of the trades, totals, net cash, nothing changed
"""

import copy
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, detect_imbalance, suggest_rebalancing)


def make(*rows, currency="GBP"):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", currency)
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


def trade_of(report, asset_type):
    """Return the trade for one type, or None."""
    found = [trade for trade in report["trades"]
             if trade["asset_type"] == asset_type]
    return found[0] if found else None


class PortfolioClasses(unittest.TestCase):
    """Problems with the portfolio are reported as codes."""

    def test_no_portfolio(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         suggest_rebalancing(None, TARGETS))

    def test_a_portfolio_with_no_holdings(self):
        portfolio = Portfolio("Main", "GIA", "GBP")
        self.assertEqual(("EMPTY_PORTFOLIO", None),
                         suggest_rebalancing(portfolio, TARGETS))

    def test_holdings_worth_nothing(self):
        portfolio = make(("AAA", "stock", 0, 10))
        self.assertEqual(("ZERO_VALUE", None),
                         suggest_rebalancing(portfolio, TARGETS))

    def test_a_portfolio_of_cash_only(self):
        portfolio = make(("CASH", "cash", 500, None))
        code, report = suggest_rebalancing(
            portfolio, {"stock": 60, "cash": 40})
        self.assertEqual("OK", code)
        self.assertEqual(["buy", "sell"],
                         sorted(t["action"] for t in report["trades"]))
        self.assertEqual(300.0, trade_of(report, "stock")["amount"])
        self.assertEqual("buy", trade_of(report, "stock")["action"])
        self.assertEqual("sell", trade_of(report, "cash")["action"])

    def test_the_currency_comes_from_the_portfolio(self):
        portfolio = make(("AAA", "stock", 1, 10), currency="USD")
        _, report = suggest_rebalancing(
            portfolio, {"stock": 50, "cash": 50})
        self.assertEqual("USD", report["currency"])

    def test_holdings_without_a_price_are_valued_at_cost(self):
        portfolio = make(("AAA", "stock", 10, None),
                         ("CASH", "cash", 10, None))
        code, report = suggest_rebalancing(
            portfolio, {"stock": 50, "cash": 50})
        self.assertEqual("OK", code)
        self.assertEqual(["AAA"], report["unpriced"])
        self.assertEqual(20.0, report["value"])

    def test_prices_are_used_when_they_are_set(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual([], report["unpriced"])
        self.assertEqual(1000.0, report["value"])


class TargetClasses(unittest.TestCase):
    """The codes of check_targets come back unchanged."""

    def test_each_kind_of_bad_targets(self):
        cases = [
            (None, "TARGETS_INVALID"),
            ({}, "TARGETS_INVALID"),
            ("stock=100", "TARGETS_INVALID"),
            ({"house": 100}, "TARGET_TYPE_INVALID"),
            ({5: 100}, "TARGET_TYPE_INVALID"),
            ({"stock": 50, "STOCK": 50}, "TARGETS_DUPLICATE"),
            ({"stock": "100"}, "TARGET_VALUE_INVALID"),
            ({"stock": True, "cash": 99}, "TARGET_VALUE_INVALID"),
            ({"stock": -5, "cash": 105}, "TARGET_VALUE_INVALID"),
            ({"stock": 50, "cash": 40}, "TARGETS_SUM_INVALID"),
        ]
        for targets, code in cases:
            with self.subTest(targets=targets):
                self.assertEqual((code, None),
                                 suggest_rebalancing(main_portfolio(),
                                                     targets))

    def test_targets_are_not_case_sensitive(self):
        _, report = suggest_rebalancing(
            main_portfolio(), {"Stock": 50, " BOND": 30, "cash": 20})
        self.assertEqual(2, len(report["trades"]))

    def test_the_portfolio_is_checked_before_the_targets(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         suggest_rebalancing(None, None))


class GapAndSmallestTradeClasses(unittest.TestCase):
    """The allowed gap and the smallest trade are checked."""

    def test_a_gap_that_is_not_a_good_number(self):
        for gap in ("5", None, True, False, [5], -1, 51, float("nan")):
            with self.subTest(gap=gap):
                self.assertEqual(
                    ("TOLERANCE_INVALID", None),
                    suggest_rebalancing(main_portfolio(), TARGETS, gap))

    def test_a_smallest_trade_that_is_not_a_good_number(self):
        for value in ("5", None, True, False, [5], -1, float("inf")):
            with self.subTest(value=value):
                self.assertEqual(
                    ("MIN_TRADE_INVALID", None),
                    suggest_rebalancing(main_portfolio(), TARGETS, 0, value))

    def test_a_bad_gap_is_reported_before_a_bad_smallest_trade(self):
        self.assertEqual(
            ("TOLERANCE_INVALID", None),
            suggest_rebalancing(main_portfolio(), TARGETS, -1, -1))

    def test_a_whole_number_and_a_float_both_work(self):
        for gap, smallest in [(5, 1), (5.0, 1.0), (0, 0), (0.0, 0.5)]:
            with self.subTest(gap=gap, smallest=smallest):
                code, _ = suggest_rebalancing(
                    main_portfolio(), TARGETS, gap, smallest)
                self.assertEqual("OK", code)


class TypeClasses(unittest.TestCase):
    """What happens to each kind of type."""

    def test_a_type_over_its_target_is_sold(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        trade = trade_of(report, "stock")
        self.assertEqual("sell", trade["action"])
        self.assertEqual(100.0, trade["amount"])
        self.assertEqual(600.0, trade["current_value"])
        self.assertEqual(500.0, trade["target_value"])
        self.assertEqual(60.0, trade["weight"])
        self.assertEqual(50.0, trade["target"])

    def test_a_type_under_its_target_is_bought(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        trade = trade_of(report, "cash")
        self.assertEqual("buy", trade["action"])
        self.assertEqual(100.0, trade["amount"])
        self.assertEqual(100.0, trade["current_value"])
        self.assertEqual(200.0, trade["target_value"])

    def test_a_type_on_target_has_no_trade(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertIsNone(trade_of(report, "bond"))

    def test_a_type_within_the_gap_is_left_alone(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 15)
        self.assertEqual([], report["trades"])
        self.assertTrue(report["balanced"])

    def test_a_type_held_without_a_target_is_sold_in_full(self):
        portfolio = make(("AAA", "stock", 5, 100), ("BBB", "bond", 5, 100))
        _, report = suggest_rebalancing(portfolio, {"stock": 100})
        trade = trade_of(report, "bond")
        self.assertEqual("sell", trade["action"])
        self.assertEqual(500.0, trade["amount"])
        self.assertEqual(0.0, trade["target_value"])
        self.assertEqual(0.0, trade["target"])
        self.assertEqual("buy", trade_of(report, "stock")["action"])

    def test_a_target_for_a_type_that_is_not_held_is_bought(self):
        portfolio = make(("AAA", "stock", 10, 100))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 75, "etf": 25})
        trade = trade_of(report, "etf")
        self.assertEqual("buy", trade["action"])
        self.assertEqual(250.0, trade["amount"])
        self.assertEqual(0.0, trade["current_value"])
        self.assertEqual(0.0, trade["weight"])

    def test_two_holdings_of_one_type_are_added_together(self):
        portfolio = make(("AAA", "stock", 2, 100), ("AAB", "stock", 4, 100),
                         ("CASH", "cash", 400, None))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 50, "cash": 50})
        self.assertEqual(100.0, trade_of(report, "stock")["amount"])
        self.assertEqual(600.0, trade_of(report, "stock")["current_value"])


class TradeClasses(unittest.TestCase):
    """A trade is kept, or left out."""

    def test_a_trade_below_the_smallest_trade_is_left_out(self):
        portfolio = make(("AAA", "stock", 55, 10), ("BBB", "bond", 30, 10),
                         ("CASH", "cash", 150, None))
        targets = {"stock": 50, "bond": 30, "cash": 20}
        _, report = suggest_rebalancing(portfolio, targets, 0, 60)
        self.assertEqual([], report["trades"])
        _, report = suggest_rebalancing(portfolio, targets, 0, 40)
        self.assertEqual(2, len(report["trades"]))

    def test_a_trade_that_rounds_to_nothing_is_left_out(self):
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 0.5)), {"stock": 99.99, "cash": 0.01})
        self.assertEqual([], report["trades"])

    def test_money_is_rounded_to_two_places(self):
        portfolio = make(("AAA", "stock", 1, 100))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 33.33, "cash": 66.67})
        stock = trade_of(report, "stock")
        self.assertEqual(("sell", 66.67, 33.33),
                         (stock["action"], stock["amount"],
                          stock["target_value"]))
        cash = trade_of(report, "cash")
        self.assertEqual(("buy", 66.67, 66.67),
                         (cash["action"], cash["amount"],
                          cash["target_value"]))
        self.assertEqual(0.0, report["net_cash"])


class ReportClasses(unittest.TestCase):
    """The shape and the totals of the report."""

    TARGETS_FIVE = {"stock": 40, "etf": 10, "bond": 30, "cash": 20}

    @staticmethod
    def five():
        """Stock 500, etf 300, bond 100 and cash 100 (1,000 in all)."""
        return make(("S", "stock", 1, 500), ("E", "etf", 1, 300),
                    ("B", "bond", 1, 100), ("CASH", "cash", 100, None))

    def test_the_trades_are_sells_first_then_buys_biggest_first(self):
        _, report = suggest_rebalancing(self.five(), self.TARGETS_FIVE)
        self.assertEqual(
            [("sell", "etf", 200.0), ("sell", "stock", 100.0),
             ("buy", "bond", 200.0), ("buy", "cash", 100.0)],
            [(t["action"], t["asset_type"], t["amount"])
             for t in report["trades"]])

    def test_the_totals_add_up(self):
        _, report = suggest_rebalancing(self.five(), self.TARGETS_FIVE)
        self.assertEqual(300.0, report["sell_total"])
        self.assertEqual(300.0, report["buy_total"])
        self.assertEqual(0.0, report["net_cash"])
        self.assertFalse(report["balanced"])

    def test_net_cash_is_positive_when_more_is_bought_than_sold(self):
        # stock is 3 over and bond 2 over (inside a gap of 3); cash is 5 under
        targets = {"stock": 57, "bond": 28, "cash": 15}
        _, report = suggest_rebalancing(main_portfolio(), targets, 3)
        self.assertEqual(["cash"], [t["asset_type"] for t in report["trades"]])
        self.assertEqual((0.0, 50.0, 50.0),
                         (report["sell_total"], report["buy_total"],
                          report["net_cash"]))

    def test_net_cash_is_negative_when_more_is_sold_than_bought(self):
        targets = {"stock": 54, "bond": 33, "cash": 13}
        _, report = suggest_rebalancing(main_portfolio(), targets, 5)
        self.assertEqual(-60.0, report["net_cash"])
        self.assertLess(report["net_cash"], 0)

    def test_the_report_repeats_the_inputs(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 2.5, 10)
        self.assertEqual(2.5, report["tolerance"])
        self.assertEqual(10.0, report["min_trade"])
        self.assertEqual(1000.0, report["value"])

    def test_a_balanced_portfolio_has_no_trades_and_zero_totals(self):
        _, report = suggest_rebalancing(
            main_portfolio(), {"stock": 60, "bond": 30, "cash": 10})
        self.assertTrue(report["balanced"])
        self.assertEqual([], report["trades"])
        self.assertEqual((0.0, 0.0, 0.0), (report["sell_total"],
                                           report["buy_total"],
                                           report["net_cash"]))

    def test_the_portfolio_is_not_changed(self):
        portfolio = main_portfolio()
        before = copy.deepcopy(portfolio)
        targets = dict(TARGETS)
        suggest_rebalancing(portfolio, targets, 1, 1)
        self.assertEqual(before, portfolio)
        self.assertEqual(TARGETS, targets)

    def test_the_gap_and_the_prices_work_as_in_detect_imbalance(self):
        portfolio = main_portfolio()
        _, balance = detect_imbalance(portfolio, TARGETS, 5)
        _, report = suggest_rebalancing(portfolio, TARGETS, 5)
        self.assertEqual(balance["value"], report["value"])
        self.assertEqual(
            sorted(balance["off_target"]),
            sorted(t["asset_type"] for t in report["trades"]))


if __name__ == "__main__":
    unittest.main()
