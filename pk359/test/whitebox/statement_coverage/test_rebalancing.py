"""White-box tests: statement coverage (user story #18).

Tool: unittest, and coverage.py to check the result. Every statement of
suggest_rebalancing runs at least once. Each test is there for the
statements that only it reaches:

  the code of detect_imbalance is not OK:
      test_a_problem_found_by_detect_imbalance
  the smallest trade is not valid:
      test_a_smallest_trade_that_is_not_valid
  a type within the gap is skipped:
      test_a_type_within_the_gap_is_skipped
  a trade of nothing is skipped:
      test_a_trade_that_rounds_to_nothing_is_skipped
  a small trade is skipped:
      test_a_trade_below_the_smallest_trade_is_skipped
  a buy and a sell are made, sorted, added up and reported:
      test_a_sell_and_a_buy_are_made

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


class StatementCoverage(unittest.TestCase):
    """One test for each group of statements."""

    def test_a_problem_found_by_detect_imbalance(self):
        self.assertEqual(("NO_PORTFOLIO", None),
                         suggest_rebalancing(None, TARGETS))

    def test_a_smallest_trade_that_is_not_valid(self):
        self.assertEqual(
            ("MIN_TRADE_INVALID", None),
            suggest_rebalancing(main_portfolio(), TARGETS, 0, -1))

    def test_a_type_within_the_gap_is_skipped(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertNotIn("bond", [t["asset_type"] for t in report["trades"]])

    def test_a_trade_that_rounds_to_nothing_is_skipped(self):
        code, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 0.5)), {"stock": 99.99, "cash": 0.01})
        self.assertEqual("OK", code)
        self.assertEqual([], report["trades"])

    def test_a_trade_below_the_smallest_trade_is_skipped(self):
        _, report = suggest_rebalancing(main_portfolio(), TARGETS, 0, 500)
        self.assertEqual([], report["trades"])
        self.assertTrue(report["balanced"])

    def test_a_sell_and_a_buy_are_made(self):
        code, report = suggest_rebalancing(main_portfolio(), TARGETS)
        self.assertEqual("OK", code)
        self.assertEqual(
            [("sell", "stock", 100.0), ("buy", "cash", 100.0)],
            [(t["action"], t["asset_type"], t["amount"])
             for t in report["trades"]])
        self.assertEqual(100.0, report["sell_total"])
        self.assertEqual(100.0, report["buy_total"])
        self.assertEqual(0.0, report["net_cash"])
        self.assertFalse(report["balanced"])
        self.assertEqual([], report["unpriced"])
        self.assertEqual("GBP", report["currency"])


if __name__ == "__main__":
    unittest.main()
