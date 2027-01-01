# Testing technique: Equivalence partitioning. Tool: unittest.

import tempfile
import unittest
from pathlib import Path

from investment_assistant.products import portfolio_text_report
from tdas1.test.report_fixtures import make_portfolio


class TestPortfolioTextReport(unittest.TestCase):
    def test_valid_portfolios(self):
        cases = [
            (make_portfolio(0), "No holdings yet."),
            (make_portfolio(), "Return: 25.00%"),
            (make_portfolio(priced=False), "No price set; valued at cost."),
        ]
        for portfolio, message in cases:
            with self.subTest(message=message):
                text = portfolio_text_report(portfolio)
                self.assertIsInstance(text, str)
                self.assertIn(message, text)

    def test_invalid_portfolios(self):
        for value in (None, [], {}, "portfolio", 10):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "valid portfolio"):
                    portfolio_text_report(value)

    def test_invalid_paths(self):
        portfolio = make_portfolio()
        cases = [(False, "must be text"), ("  ", "cannot be empty"),
                 ("report.csv", "must end in"), ("report.pdf", "must end in"),
                 ("report", "must end in")]
        for path, reason in cases:
            with self.subTest(path=path), self.assertRaisesRegex(
                    ValueError, reason):
                portfolio_text_report(portfolio, path)

    def test_new_existing_and_unavailable_files(self):
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Summary.Txt"
            text = portfolio_text_report(portfolio, str(path))
            self.assertEqual(text, path.read_text(encoding="utf-8"))
            with self.assertRaisesRegex(ValueError, "already exists"):
                portfolio_text_report(make_portfolio(0), str(path))
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            missing = path.parent / "unknown" / "report.txt"
            with self.assertRaisesRegex(ValueError, "could not be saved"):
                portfolio_text_report(portfolio, str(missing))
