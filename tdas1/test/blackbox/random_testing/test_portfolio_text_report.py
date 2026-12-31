# Testing technique: Random Testing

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

    def test_random_portfolio_values(self):
        rng = random.Random(27)
        for _ in range(50):
            portfolio = make_portfolio(0)
            expected = 0
            count = rng.randint(1, 10)
            for index in range(count):
                symbol = f"S{index}"
                quantity = rng.randint(1, 20)
                price = rng.randint(1, 500)
                portfolio.holdings[symbol] = Holding(
                    symbol, "stock", quantity, 100
                )
                portfolio.prices[symbol] = price
                expected += quantity * price
            report = portfolio_text_report(portfolio)
            self.assertIn(f"Total value: {expected:,.2f}", report)
