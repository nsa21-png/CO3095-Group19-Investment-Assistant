# Testing technique: Equivalence Partitioning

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

    def test_valid_portfolio(self):
        self.assertIsInstance(portfolio_text_report(make_portfolio()), str)

    def test_invalid_portfolios(self):
        for value in (None, [], {}, "portfolio", 10):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    portfolio_text_report(value)

    def test_invalid_extensions(self):
        for path in ("report.csv", "report.pdf", "report"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    portfolio_text_report(make_portfolio(), path)
