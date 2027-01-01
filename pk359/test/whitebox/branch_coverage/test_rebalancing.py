"""White-box tests: branch coverage (user story #18).

Tool: unittest, and coverage.py with --branch to check the result. Every
decision of suggest_rebalancing is made to go both ways:

  code != OK                      true: NO_PORTFOLIO      false: a good run
  the smallest trade is not       true: -1                false: 0
  valid
  for each row                    enters the loop         leaves it after
                                                          the last row
  status == "ok"                  true: bond is on target false: stock
  amount == 0 or abs(amount) <    true: rounds to nothing false: kept
  the smallest trade              or too small
  "buy" if amount > 0 else "sell" buy: cash               sell: stock
  the sum of the sells, of the    a sell is added         a buy is not (and
  buys                                                    the reverse)
  the report is balanced          no trade                trades

Run with:  python -m coverage run --branch -m unittest <this module>
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, suggest_rebalancing)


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


class BranchCoverage(unittest.TestCase):
    """Both ways of every decision."""

    def test_the_first_code_is_not_ok(self):
        for portfolio, targets, code in [
                (None, TARGETS, "NO_PORTFOLIO"),
                (main_portfolio(), None, "TARGETS_INVALID"),
                (make(), TARGETS, "EMPTY_PORTFOLIO")]:
            with self.subTest(code=code):
                self.assertEqual((code, None),
                                 suggest_rebalancing(portfolio, targets))

    def test_the_first_code_is_ok(self):
        self.assertEqual(
            "OK", suggest_rebalancing(main_portfolio(), TARGETS)[0])

    def test_a_smallest_trade_that_is_not_valid(self):
        for smallest in (-1, "1", None, True, 10 ** 12 + 1):
            with self.subTest(smallest=smallest):
                self.assertEqual(
                    ("MIN_TRADE_INVALID", None),
                    suggest_rebalancing(
                        main_portfolio(), TARGETS, 0, smallest))

    def test_a_smallest_trade_that_is_valid(self):
        self.assertEqual(
            "OK", suggest_rebalancing(main_portfolio(), TARGETS, 0, 0)[0])

    def test_a_row_on_target_is_skipped_and_the_others_are_not(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual(["stock", "cash"],
                         [t["asset_type"] for t in report["trades"]])

    def test_every_row_on_target_means_the_loop_adds_nothing(self):
        _, report = suggest_rebalancing(
            main_portfolio(), {"stock": 60, "bond": 30, "cash": 10})
        self.assertEqual([], report["trades"])
        self.assertTrue(report["balanced"])

    def test_a_trade_of_nothing_is_skipped(self):
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 0.5)), {"stock": 99.99, "cash": 0.01})
        self.assertEqual([], report["trades"])

    def test_a_trade_under_the_smallest_trade_is_skipped(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 100.01)
        self.assertEqual([], report["trades"])

    def test_a_trade_at_the_smallest_trade_is_kept(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 100)
        self.assertEqual(2, len(report["trades"]))

    def test_a_sell_and_a_buy(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual(["sell", "buy"],
                         [t["action"] for t in report["trades"]])

    def test_sells_with_a_buy_and_sells_alone(self):
        targets = {"stock": 50, "bond": 30, "cash": 10, "etf": 10}
        _, report = suggest_rebalancing(main_portfolio(), targets, 0, 0)
        self.assertEqual({"sell", "buy"},
                         {t["action"] for t in report["trades"]})
        _, report = suggest_rebalancing(
            main_portfolio(), {"stock": 54, "bond": 33, "cash": 13}, 5)
        self.assertEqual(["sell"], [t["action"] for t in report["trades"]])
        self.assertEqual(0.0, report["buy_total"])

    def test_only_buys(self):
        _, report = suggest_rebalancing(
            main_portfolio(), {"stock": 57, "bond": 28, "cash": 15}, 3)
        self.assertEqual(["buy"], [t["action"] for t in report["trades"]])
        self.assertEqual(0.0, report["sell_total"])

    def test_the_sort_puts_a_sell_before_a_buy_whatever_the_order(self):
        portfolio = make(("AAA", "bond", 6, 100), ("BBB", "cash", 400, None))
        _, report = suggest_rebalancing(
            portfolio, {"bond": 10, "cash": 20, "stock": 70})
        self.assertEqual(
            [("sell", "bond"), ("sell", "cash"), ("buy", "stock")],
            [(t["action"], t["asset_type"]) for t in report["trades"]])


if __name__ == "__main__":
    unittest.main()
