# Testing technique: Mutation Testing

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

    def test_calculation_mutants(self):
        import inspect

        source = inspect.getsource(portfolio_text_report)
        portfolio = make_portfolio()

        mutations = [
            ("value / report", "value * report", "stock: 100.00%"),
            ("gain:.2f", "gain:.0f", "Return: 25.00%"),
            ("if not row", "if row", "No price set"),
        ]

        baseline = portfolio_text_report(portfolio)

        for original, replacement, marker in mutations:
            with self.subTest(mutation=original):
                self.assertIn(original, source)
                mutated = source.replace(original, replacement, 1)
                namespace = {}
                exec(mutated, namespace)
                result = namespace["portfolio_text_report"](portfolio)
                self.assertNotEqual(result, baseline)
                self.assertNotEqual(marker in result, marker in baseline)
