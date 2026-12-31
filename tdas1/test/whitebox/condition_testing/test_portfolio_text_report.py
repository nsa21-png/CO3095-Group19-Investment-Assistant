# Testing technique: Condition Testing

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

    def test_portfolio_type_condition(self):
        self.assertIsInstance(portfolio_text_report(make_portfolio()), str)
        with self.assertRaises(ValueError):
            portfolio_text_report(None)

    def test_path_conditions(self):
        portfolio = make_portfolio()
        self.assertIsInstance(portfolio_text_report(portfolio, None), str)
        for path in (10, "", "   ", "report.pdf"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    portfolio_text_report(portfolio, path)

    def test_zero_value_condition(self):
        portfolio = make_portfolio(0)
        portfolio.holdings["SMALL"] = Holding("SMALL", "stock", 0.0001, 0.0001)
        report = portfolio_text_report(portfolio)
        self.assertIn("stock: 0.00%", report)
