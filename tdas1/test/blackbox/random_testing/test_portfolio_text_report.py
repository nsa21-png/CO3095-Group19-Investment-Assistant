# Testing technique: Random testing. Tool: unittest.

import random
import tempfile
import unittest
from pathlib import Path

from investment_assistant.portfolio import Holding
from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio


class TestPortfolioTextReport(unittest.TestCase):
    def test_random_portfolio_values(self):
        rng = random.Random(27)
        with tempfile.TemporaryDirectory() as folder:
            for trial in range(50):
                portfolio = make_portfolio(0)
                count = rng.randint(0, 10)
                cost = value = unpriced = 0
                for index in range(count):
                    symbol = f"S{index}"
                    quantity = rng.randint(1, 20)
                    unit_cost = rng.randint(1, 500)
                    asset = rng.choice(("stock", "bond", "fund", "etf"))
                    portfolio.holdings[symbol] = Holding(
                        symbol, asset, quantity, unit_cost
                    )
                    if rng.choice((True, False)):
                        price = rng.randint(1, 500)
                        portfolio.prices[symbol] = price
                    else:
                        price = unit_cost
                        unpriced += 1
                    cost += quantity * unit_cost
                    value += quantity * price
                with self.subTest(trial=trial, count=count):
                    report = portfolio_text_report(portfolio)
                    self.assertIn(f"Total value: {value:,.2f}", report)
                    self.assertEqual(report.count("No price set"), unpriced)
                    if count:
                        self.assertIn(f"Total cost: {cost:,.2f}", report)
                        gain = value - cost
                        self.assertIn(f"Unrealised gain/loss: {gain:,.2f}",
                                      report)
                    else:
                        self.assertIn("No holdings yet.", report)
                    path = Path(folder) / f"report{trial}.txt"
                    exported = portfolio_text_report(portfolio, str(path))
                    self.assertEqual(exported, report)
                    self.assertEqual(path.read_text(encoding="utf-8"), report)

    def test_keep_the_first_export_at_a_reused_filename(self):
        rng = random.Random(207)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"portfolio{rng.randrange(1000)}.txt"
            first = make_portfolio(rng.randrange(1, 10))
            saved = portfolio_text_report(first, str(path))
            second = make_portfolio(rng.randrange(10, 20), priced=False)
            with self.assertRaisesRegex(ValueError, "already exists"):
                portfolio_text_report(second, str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), saved)

    def test_invalid_destinations(self):
        rng = random.Random(81)
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            for trial in range(20):
                suffix = rng.choice(("csv", "py", "txt.bak", "log"))
                name = Path(folder) / f"{trial}.{suffix}"
                invalid = rng.choice((str(name), " " * trial, trial))
                with self.subTest(path=invalid), self.assertRaises(ValueError):
                    portfolio_text_report(portfolio, invalid)
            self.assertEqual(list(Path(folder).iterdir()), [])
