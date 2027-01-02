# Testing technique: Branch coverage. Tool: unittest.

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from investment_assistant.portfolio import Holding
from investment_assistant.products import portfolio_text_report as run
from tdas1.test.report_fixtures import make_portfolio, small_position


class TestPortfolioTextReport(unittest.TestCase):
    def test_invalid_portfolio_and_unexpected_status(self):
        with self.assertRaisesRegex(ValueError, "valid portfolio"):
            run(None)
        with patch("investment_assistant.portfolio.portfolio_performance",
                   return_value=("UNKNOWN", None)):
            with self.assertRaisesRegex(ValueError, "UNKNOWN"):
                run(make_portfolio())

    def test_empty_portfolio_skips_the_holdings_section(self):
        report = run(make_portfolio(0))
        self.assertIn("No holdings yet.\nTotal value: 0.00", report)
        self.assertNotIn("ASSET ALLOCATION", report)

    def test_priced_and_unpriced_holdings_share_an_asset_type(self):
        portfolio = make_portfolio(2, priced=False)
        portfolio.prices["STOCK0"] = 50
        portfolio.holdings["B"] = Holding("B", "bond", 1, 100)
        portfolio.prices["B"] = 100
        report = run(portfolio)
        self.assertIn("STOCK1 (stock): 200.00\n  No price set", report)
        self.assertEqual(report.count("valued at cost"), 1)
        self.assertIn("STOCK0 (stock): 100.00", report)
        self.assertIn("Number of holdings: 3", report)
        self.assertIn("Total cost: 500.00", report)
        self.assertIn("Total value: 400.00", report)
        self.assertIn("Unrealised gain/loss: -100.00", report)
        self.assertIn("Return: -20.00%", report)
        self.assertIn("ASSET ALLOCATION\nbond: 25.00%\nstock: 75.00%", report)

    def test_rounded_zero_has_no_return_or_division(self):
        report = run(small_position())
        self.assertNotIn("Return:", report)
        self.assertIn("stock: 0.00%", report)

    def test_destination_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            wrong = Path(folder) / "report.md"
            cases = [(42, "must be text"), ("  ", "cannot be empty"),
                     (str(wrong), "must end in")]
            for path, error in cases:
                with self.subTest(path=path), self.assertRaisesRegex(
                        ValueError, error):
                    run(make_portfolio(), path)
            self.assertFalse(wrong.exists())

    def test_export_success_and_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"
            text = run(make_portfolio(), str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            self.assertNotIn("No price set", text)
            with self.assertRaisesRegex(ValueError, "already exists"):
                run(make_portfolio(0), str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            missing = path.parent / "missing" / path.name
            with self.assertRaisesRegex(ValueError, "could not be saved"):
                run(make_portfolio(), str(missing))
            self.assertFalse(missing.exists())
