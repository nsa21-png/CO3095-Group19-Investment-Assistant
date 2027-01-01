"""White-box tests: loop testing (user story #18).

Tool: unittest. Each loop is run zero times (when that is possible), once,
twice, a typical number of times and the most that is possible, and the
loop is left out early by an error before it.

suggest_rebalancing
  L1  for each row of the balance check (one for each type that is held
      or has a target): it runs at least once, because targets cannot be
      empty. It runs 1, 2, 3 and 6 times (one for each asset type, and
      there are no more types). An error before the loop (a missing
      portfolio, bad targets, a bad gap, a bad smallest trade) means that
      it runs 0 times.
      In each run the row is skipped (on target, a trade of nothing or a
      small trade) or made into a trade. The rows come biggest gap first
      and the amount follows the gap, so the skipped rows are always the
      last ones: none, the last one, the last few, or all of them
      (skipping the first skips every row).
  L2  the sums of the sells and of the buys, over the trades: 0, 1, 2 and
      6 trades.
"""

import unittest

from investment_assistant.portfolio import (
    ASSET_TYPES, Holding, Portfolio, suggest_rebalancing)


def make(*rows):
    """Return a portfolio. A row is (symbol, type, quantity, price)."""
    portfolio = Portfolio("Main", "GIA", "GBP")
    for symbol, asset_type, quantity, price in rows:
        portfolio.holdings[symbol] = Holding(
            symbol, asset_type, quantity, 1.0)
        if price is not None:
            portfolio.prices[symbol] = price
    return portfolio


def six_types():
    """100 of each of the six types (600 in all)."""
    return make(("S", "stock", 1, 100), ("E", "etf", 1, 100),
                ("F", "fund", 1, 100), ("B", "bond", 1, 100),
                ("C", "cash", 100, None), ("X", "crypto", 1, 100))


def types_of(report):
    """Return the types of the trades, in order."""
    return [trade["asset_type"] for trade in report["trades"]]


class RowLoop(unittest.TestCase):
    """L1: the loop over the rows."""

    def test_zero_runs_because_of_an_error_before_the_loop(self):
        good = {"stock": 100}
        portfolio = make(("AAA", "stock", 1, 100))
        for args in [(None, good), (portfolio, None), (portfolio, good, -1),
                     (portfolio, good, 0, -1), (make(), good)]:
            with self.subTest(args=args):
                code, report = suggest_rebalancing(*args)
                self.assertNotEqual("OK", code)
                self.assertIsNone(report)

    def test_one_row(self):
        # one type held and targeted is the whole portfolio: no trade
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 100)), {"stock": 100})
        self.assertEqual([], report["trades"])
        self.assertTrue(report["balanced"])

    def test_two_rows(self):
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 100)), {"stock": 50, "cash": 50})
        self.assertEqual(["stock", "cash"], types_of(report))

    def test_three_rows(self):
        portfolio = make(("AAA", "stock", 1, 100), ("BBB", "bond", 1, 100),
                         ("CCC", "etf", 1, 100))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 20, "bond": 40, "etf": 40})
        self.assertEqual(["stock", "bond", "etf"], types_of(report))

    def test_six_rows_all_traded(self):
        targets = {"stock": 30, "etf": 10, "fund": 20, "bond": 15,
                   "cash": 5, "crypto": 20}
        _, report = suggest_rebalancing(six_types(), targets)
        self.assertEqual(6, len(report["trades"]))
        self.assertEqual(set(ASSET_TYPES), set(types_of(report)))

    def test_six_rows_none_traded(self):
        targets = {name: 100 / 6 for name in ASSET_TYPES}
        _, report = suggest_rebalancing(six_types(), targets, 1)
        self.assertEqual([], report["trades"])

    def test_the_first_row_skipped_means_every_row_is_skipped(self):
        # the rows come biggest gap first, so when the first row is not
        # traded no other row can be
        portfolio = make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                         ("CASH", "cash", 100, None))
        targets = {"stock": 50, "bond": 30, "cash": 20}
        for kwargs in [dict(tolerance=10), dict(min_trade=100.01)]:
            with self.subTest(**kwargs):
                _, report = suggest_rebalancing(portfolio, targets, **kwargs)
                self.assertEqual([], report["trades"])

    def test_the_last_rows_skipped_and_the_first_kept(self):
        # gaps: stock +10, cash -10, bond 0 (the last row is skipped), and
        # with a gap of 5: stock +6, bond -3, cash -3 (two rows skipped)
        portfolio = make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                         ("CASH", "cash", 100, None))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 50, "bond": 30, "cash": 20})
        self.assertEqual(["stock", "cash"], types_of(report))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 54, "bond": 33, "cash": 13}, 5)
        self.assertEqual(["stock"], types_of(report))

    def test_the_smallest_trade_skips_the_rows_with_the_smallest_gaps(self):
        portfolio = make(("S", "stock", 1, 500), ("E", "etf", 1, 300),
                         ("B", "bond", 1, 100), ("CASH", "cash", 100, None))
        targets = {"stock": 40, "etf": 10, "bond": 30, "cash": 20}
        for smallest, traded in [(0, ["etf", "stock", "bond", "cash"]),
                                 (150, ["etf", "bond"]), (200, ["etf",
                                                                "bond"]),
                                 (201, [])]:
            with self.subTest(smallest=smallest):
                _, report = suggest_rebalancing(
                    portfolio, targets, 0, smallest)
                self.assertEqual(traded, types_of(report))

    def test_every_row_skipped(self):
        _, report = suggest_rebalancing(
            six_types(), {name: 100 / 6 for name in ASSET_TYPES})
        self.assertEqual(0, len(report["trades"]))


class SumLoops(unittest.TestCase):
    """L2: the sums over the trades."""

    def test_zero_trades(self):
        _, report = suggest_rebalancing(
            make(("AAA", "stock", 1, 100)), {"stock": 100})
        self.assertEqual((0.0, 0.0), (report["sell_total"],
                                      report["buy_total"]))

    def test_one_trade(self):
        portfolio = make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                         ("CASH", "cash", 100, None))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 54, "bond": 33, "cash": 13}, 5)
        self.assertEqual((60.0, 0.0), (report["sell_total"],
                                       report["buy_total"]))

    def test_two_trades(self):
        portfolio = make(("AAA", "stock", 6, 100), ("BBB", "bond", 3, 100),
                         ("CASH", "cash", 100, None))
        _, report = suggest_rebalancing(
            portfolio, {"stock": 50, "bond": 30, "cash": 20})
        self.assertEqual((100.0, 100.0), (report["sell_total"],
                                          report["buy_total"]))

    def test_six_trades(self):
        targets = {"stock": 30, "etf": 10, "fund": 20, "bond": 15,
                   "cash": 5, "crypto": 20}
        _, report = suggest_rebalancing(six_types(), targets)
        self.assertEqual(report["sell_total"], report["buy_total"])
        self.assertEqual(120.0, report["sell_total"])

    def test_many_sells_and_one_buy(self):
        targets = {"stock": 0, "etf": 0, "fund": 0, "bond": 0, "cash": 0,
                   "crypto": 100}
        _, report = suggest_rebalancing(six_types(), targets)
        self.assertEqual(
            ["sell"] * 5 + ["buy"],
            [t["action"] for t in report["trades"]])
        self.assertEqual((500.0, 500.0), (report["sell_total"],
                                          report["buy_total"]))


if __name__ == "__main__":
    unittest.main()
