# Testing technique: Category Partition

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

    def test_portfolio_categories(self):
        for count in (0, 1, 3):
            for priced in (True, False):
                with self.subTest(count=count, priced=priced):
                    portfolio = make_portfolio(count, priced)
                    report = portfolio_text_report(portfolio)
                    self.assertIn("PORTFOLIO REPORT", report)
                    if count and not priced:
                        self.assertIn("valued at cost", report)

    def test_destination_categories(self):
        portfolio = make_portfolio()
        with tempfile.TemporaryDirectory() as folder:
            valid = str(Path(folder) / "report.txt")
            portfolio_text_report(portfolio, valid)
            for path in ("", 42, "report.csv", valid):
                with self.subTest(path=path):
                    with self.assertRaises(ValueError):
                        portfolio_text_report(portfolio, path)
