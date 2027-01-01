# Testing technique: Statement coverage. Tool: unittest.

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio, small_position


class TestPortfolioTextReport(unittest.TestCase):
    def test_report_and_export_statements(self):
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"
            report = portfolio_text_report(portfolio, str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), report)
            self.assertIn("Total cost: 200.00", report)
            self.assertIn("Total value: 250.00", report)
            self.assertIn("Unrealised gain/loss: 50.00", report)
            self.assertIn("Return: 25.00%", report)
            self.assertIn("stock: 100.00%", report)

    def test_empty_and_unpriced_sections(self):
        empty = portfolio_text_report(make_portfolio(0))
        self.assertIn("No holdings yet.\nTotal value: 0.00", empty)
        report = portfolio_text_report(make_portfolio(priced=False))
        self.assertIn("STOCK0 (stock): 200.00", report)
        self.assertIn("No price set; valued at cost.", report)
        self.assertIn("Return: 0.00%", report)
        zero = portfolio_text_report(small_position())
        self.assertIn("stock: 0.00%", zero)
        self.assertNotIn("Return:", zero)

    def test_validation_messages(self):
        portfolio = make_portfolio()
        with self.assertRaisesRegex(ValueError, "valid portfolio"):
            portfolio_text_report({})
        cases = [(1, "File path must be text."),
                 ("", "File path cannot be empty."),
                 ("report.csv", "Report file must end in .txt.")]
        for path, expected in cases:
            with self.subTest(path=path), self.assertRaises(ValueError) as err:
                portfolio_text_report(portfolio, path)
            self.assertEqual(str(err.exception), expected)

    def test_file_error_handlers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "old.txt"
            path.write_text("Original", encoding="utf-8")
            portfolio = make_portfolio()
            with self.assertRaisesRegex(ValueError, "already exists"):
                portfolio_text_report(portfolio, str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), "Original")
            missing = path.parent / "missing" / "new.txt"
            with self.assertRaisesRegex(ValueError, "could not be saved"):
                portfolio_text_report(portfolio, str(missing))

    def test_defensive_error_handler(self):
        with patch("investment_assistant.portfolio.portfolio_performance",
                   return_value=("UNEXPECTED_ERROR", None)):
            with self.assertRaisesRegex(ValueError, "UNEXPECTED_ERROR"):
                portfolio_text_report(make_portfolio())
