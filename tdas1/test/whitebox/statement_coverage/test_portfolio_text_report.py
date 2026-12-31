# Testing technique: Statement Coverage

import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from investment_assistant.portfolio import Portfolio, Holding
from investment_assistant.products import portfolio_text_report


def make_portfolio(count=1, priced=True):
    portfolio = Portfolio("Test Portfolio", "GIA", "GBP")
    for index in range(count):
        symbol = f"STOCK{index}"
        portfolio.holdings[symbol] = Holding(symbol, "stock", 2, 100)
        if priced:
            portfolio.prices[symbol] = 125
    return portfolio


class TestPortfolioTextReport(unittest.TestCase):

    def test_report_and_export_statements(self):
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"
            report = portfolio_text_report(portfolio, str(path))
            self.assertEqual(path.read_text(), report)
            self.assertIn("Total cost: 200.00", report)
            self.assertIn("Total value: 250.00", report)
            self.assertIn("Unrealised gain/loss: 50.00", report)
            self.assertIn("Return: 25.00%", report)
            self.assertIn("stock: 100.00%", report)


class TestUnexpectedPerformanceResponse(unittest.TestCase):

    def test_defensive_error_handler(self):
        portfolio = Portfolio("Test", "GIA", "GBP")

        with patch(
            "investment_assistant.portfolio.portfolio_performance",
            return_value=("UNEXPECTED_ERROR", None),
        ):
            with self.assertRaisesRegex(
                ValueError, "UNEXPECTED_ERROR"
            ):
                portfolio_text_report(portfolio)
