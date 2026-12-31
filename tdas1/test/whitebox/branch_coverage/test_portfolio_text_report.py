# Testing technique: Branch Coverage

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

    def test_empty_and_nonempty(self):
        self.assertIn(
            "No holdings yet.", portfolio_text_report(make_portfolio(0))
        )
        self.assertIn("HOLDINGS", portfolio_text_report(make_portfolio()))

    def test_priced_and_unpriced(self):
        self.assertNotIn(
            "valued at cost", portfolio_text_report(make_portfolio())
        )
        self.assertIn(
            "valued at cost",
            portfolio_text_report(make_portfolio(priced=False)),
        )

    def test_export_success_and_failure(self):
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.txt"
            portfolio_text_report(portfolio, str(path))
            with self.assertRaises(ValueError):
                portfolio_text_report(portfolio, str(path))
            missing = Path(folder) / "missing" / "report.txt"
            with self.assertRaises(ValueError):
                portfolio_text_report(portfolio, str(missing))
