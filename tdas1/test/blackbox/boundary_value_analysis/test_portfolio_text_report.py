# Testing technique: Boundary Value Analysis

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

    def test_empty_boundary(self):
        report = portfolio_text_report(make_portfolio(0))
        self.assertIn("Total value: 0.00", report)

    def test_single_holding(self):
        report = portfolio_text_report(make_portfolio(1))
        self.assertIn("Number of holdings: 1", report)

    def test_two_holdings(self):
        report = portfolio_text_report(make_portfolio(2))
        self.assertIn("Number of holdings: 2", report)

    def test_empty_path_boundary(self):
        with self.assertRaises(ValueError):
            portfolio_text_report(make_portfolio(), "")
