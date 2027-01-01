# Testing technique: Loop testing. Tool: unittest.

import tempfile
import unittest
from pathlib import Path

from investment_assistant.portfolio import ASSET_TYPES, MAX_HOLDINGS, Holding
from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio


class TestPortfolioTextReport(unittest.TestCase):
    def test_holding_loop_iterations(self):
        with tempfile.TemporaryDirectory() as folder:
            for count in (0, 1, 2, 3, 10, MAX_HOLDINGS):
                portfolio = make_portfolio(count)
                if count:
                    # The last holding has no current price.
                    portfolio.prices.pop(f"STOCK{count - 1}")
                with self.subTest(count=count):
                    path = Path(folder) / f"{count}.txt"
                    text = portfolio_text_report(portfolio, str(path))
                    self.assertEqual(path.read_text(encoding="utf-8"), text)
                    self.assertEqual(text.count("(stock):"), count)
                    if count == 0:
                        self.assertIn("No holdings yet.", text)
                        self.assertNotIn("ASSET ALLOCATION", text)
                    else:
                        self.assertIn(f"Number of holdings: {count}", text)
                        self.assertEqual(text.count("No price set"), 1)
                        self.assertEqual(text.count("stock: 100.00%"), 1)
                        total = 250 * count - 50
                        self.assertIn(f"Total value: {total:,.2f}", text)

    def test_allocation_loop_runs_once_per_distinct_asset(self):
        for count in (1, 2, 3, len(ASSET_TYPES)):
            portfolio = make_portfolio(0)
            kinds = ASSET_TYPES[:count]
            for i, kind in enumerate(kinds):
                code = f"P{i}"
                portfolio.holdings[code] = Holding(code, kind, 1, 1)
            with self.subTest(kinds=kinds):
                text = portfolio_text_report(portfolio)
                allocation = text.split("ASSET ALLOCATION\n")[1].splitlines()
                expected = [f"{k}: {100/count:.2f}%" for k in sorted(kinds)]
                self.assertEqual(allocation, expected + ["=" * 40])

    def test_repeated_asset_types_with_zero_rounded_value(self):
        portfolio = make_portfolio(0)
        for code, kind in (("A", "fund"), ("B", "stock"), ("C", "fund")):
            portfolio.holdings[code] = Holding(code, kind, 0.0001, 1)
        text = portfolio_text_report(portfolio)
        self.assertEqual(text.count("No price set"), 3)
        self.assertIn("fund: 0.00%\nstock: 0.00%", text)
        self.assertNotIn("Return:", text)

    def test_failed_exports_after_the_last_holding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "summary.txt"
            first = portfolio_text_report(make_portfolio(0), str(path))
            missing = path.parent / "missing" / path.name
            for count in (1, MAX_HOLDINGS):
                portfolio = make_portfolio(count, priced=False)
                with self.subTest(count=count):
                    with self.assertRaisesRegex(ValueError, "already exists"):
                        portfolio_text_report(portfolio, str(path))
                    with self.assertRaisesRegex(ValueError, "could not"):
                        portfolio_text_report(portfolio, str(missing))
                    self.assertEqual(path.read_text(encoding="utf-8"), first)

    def test_multiple_asset_categories(self):
        portfolio = make_portfolio()
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 250, 1)
        report = portfolio_text_report(portfolio)
        self.assertIn("cash: 50.00%", report)
        self.assertIn("stock: 50.00%", report)
