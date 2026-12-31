"""Black-box tests: random testing (user story #15).

Tool: unittest with Python's random module. Portfolios and prices are
generated from a fixed seed, so every run is the same. The tests check
properties that must hold for every input: nothing raises, the portfolio is
not changed, the rows are in order, the totals add up, the weights add up to
about 100, a holding without a usable price shows no gain, and best and
worst are the highest and lowest percentages.
"""

import random
import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, portfolio_performance, value_holding)

SEED = 3591
RUNS = 400
KINDS = ["stock", "etf", "fund", "bond", "crypto"]
JUNK = [None, "5", True, 0, -3, float("nan"), float("inf"), 1e308, [], {}]


class TestRandom(unittest.TestCase):
    def setUp(self):
        self.random = random.Random(SEED)

    def random_holding(self, symbol):
        kind = "cash" if symbol == "CASH" else self.random.choice(KINDS)
        quantity = round(self.random.uniform(0.01, 500), 4)
        cost = 1.0 if kind == "cash" else round(
            self.random.choice([0.0, self.random.uniform(0.01, 900)]), 4)
        return Holding(symbol, kind, quantity, cost)

    def random_portfolio(self):
        portfolio = Portfolio("Main", "GIA", "GBP")
        symbols = ["S%d" % index
                   for index in range(self.random.randint(1, 12))]
        if self.random.random() < 0.4:
            symbols.append("CASH")
        for symbol in symbols:
            portfolio.holdings[symbol] = self.random_holding(symbol)
            roll = self.random.random()
            if roll < 0.6:
                portfolio.prices[symbol] = round(
                    self.random.uniform(0.01, 1000), 4)
            elif roll < 0.8:
                portfolio.prices[symbol] = self.random.choice(JUNK)
        return portfolio

    def test_nothing_raises_and_the_portfolio_is_not_changed(self):
        for _ in range(RUNS):
            portfolio = self.random_portfolio()
            before = ({k: (h.quantity, h.average_cost)
                       for k, h in portfolio.holdings.items()},
                      dict(portfolio.prices).keys())
            code, report = portfolio_performance(portfolio)
            after = ({k: (h.quantity, h.average_cost)
                      for k, h in portfolio.holdings.items()},
                     dict(portfolio.prices).keys())
            self.assertEqual("OK", code)
            self.assertEqual(before, after)
            self.assertEqual(len(portfolio.holdings), len(report["rows"]))

    def test_rows_are_in_order_and_totals_add_up(self):
        for _ in range(RUNS):
            code, report = portfolio_performance(self.random_portfolio())
            rows = report["rows"]
            with self.subTest(rows=len(rows)):
                keys = [(-row["value"], row["symbol"]) for row in rows]
                self.assertEqual(sorted(keys), keys)
                self.assertAlmostEqual(
                    sum(r["cost"] for r in rows), report["cost"], delta=0.01)
                self.assertAlmostEqual(
                    sum(r["value"] for r in rows), report["value"],
                    delta=0.01)
                self.assertAlmostEqual(
                    report["value"] - report["cost"], report["gain"],
                    delta=0.011)

    def test_weights_add_up_to_100_unless_the_value_is_zero(self):
        for _ in range(RUNS):
            code, report = portfolio_performance(self.random_portfolio())
            total = sum(row["weight"] for row in report["rows"])
            with self.subTest(value=report["value"]):
                if report["value"] > 0:
                    self.assertAlmostEqual(100.0, total, delta=0.005 * 14)
                else:
                    self.assertEqual(0.0, total)
                for row in report["rows"]:
                    self.assertTrue(0.0 <= row["weight"] <= 100.0)

    def test_a_holding_without_a_usable_price_shows_no_gain(self):
        for _ in range(RUNS):
            portfolio = self.random_portfolio()
            code, report = portfolio_performance(portfolio)
            for row in report["rows"]:
                with self.subTest(symbol=row["symbol"]):
                    if not row["priced"]:
                        self.assertEqual(0.0, row["gain"])
                        self.assertIn(row["symbol"], report["unpriced"])
                    else:
                        self.assertNotIn(row["symbol"], report["unpriced"])
            self.assertEqual(sorted(report["unpriced"]), report["unpriced"])

    def test_best_and_worst_are_the_highest_and_lowest_percentages(self):
        for _ in range(RUNS):
            code, report = portfolio_performance(self.random_portfolio())
            eligible = {
                row["symbol"]: row["gain_percent"] for row in report["rows"]
                if row["priced"] and row["asset_type"] != "cash"
                and row["gain_percent"] is not None}
            with self.subTest(eligible=len(eligible)):
                if not eligible:
                    self.assertEqual((None, None),
                                     (report["best"], report["worst"]))
                    continue
                self.assertEqual(
                    max(eligible.values()), eligible[report["best"]])
                self.assertEqual(
                    min(eligible.values()), eligible[report["worst"]])

    def test_value_holding_matches_price_times_quantity(self):
        for _ in range(RUNS):
            holding = self.random_holding("S1")
            price = round(self.random.uniform(0.01, 1000), 4)
            row = value_holding(holding, price)
            self.assertAlmostEqual(
                holding.quantity * price, row["value"], delta=0.005)
            self.assertAlmostEqual(
                holding.quantity * (price - holding.average_cost),
                row["gain"], delta=0.011)


if __name__ == "__main__":
    unittest.main()
