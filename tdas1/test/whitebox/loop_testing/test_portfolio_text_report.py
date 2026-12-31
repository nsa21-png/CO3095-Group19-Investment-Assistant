# Testing technique: Loop Testing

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

    def test_holding_loop_iterations(self):
        for count in (0, 1, 2, 10):
            with self.subTest(count=count):
                report = portfolio_text_report(make_portfolio(count))
                if count == 0:
                    self.assertIn("No holdings yet.", report)
                else:
                    self.assertIn(f"Number of holdings: {count}", report)

    def test_multiple_asset_categories(self):
        portfolio = make_portfolio()
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 250, 1)
        report = portfolio_text_report(portfolio)
        self.assertIn("cash: 50.00%", report)
        self.assertIn("stock: 50.00%", report)
