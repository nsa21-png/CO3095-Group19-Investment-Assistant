# Testing technique: Menu integration testing. Tool: unittest.

import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from investment_assistant.portfolio import Holding, Portfolio
from investment_assistant.portfolio_menu import PORTFOLIO_MENU
from investment_assistant.product_menu import ProductMenu
from investment_assistant.profile_menu import PROFILE_MENU


class TestSuitabilityMenu(unittest.TestCase):
    def setUp(self):
        self.portfolio = Portfolio("Demo", "ISA", "GBP")
        self.enterContext(patch.object(
            PROFILE_MENU, "final_risk", return_value={"level": "low"}
        ))
        self.enterContext(patch.object(
            PORTFOLIO_MENU, "choose", return_value=self.portfolio
        ))

    def test_saved_portfolio(self):
        self.portfolio.holdings["ABC"] = Holding("ABC", "stock", 1, 10)
        self.portfolio.prices["ABC"] = 20
        with redirect_stdout(StringIO()) as output:
            ProductMenu.show_suitability()
        self.assertIn("Above profile risk limit", output.getvalue())

    def test_no_holdings(self):
        with self.assertRaisesRegex(
            ValueError, "Choose a portfolio with holdings"
        ):
            ProductMenu.show_suitability()

    def test_unpriced(self):
        self.portfolio.holdings["ABC"] = Holding("ABC", "stock", 1, 10)
        with self.assertRaisesRegex(ValueError, "Set current prices"):
            ProductMenu.show_suitability()
