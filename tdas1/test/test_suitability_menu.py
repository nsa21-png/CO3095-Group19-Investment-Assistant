import unittest
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout
from investment_assistant.product_menu import ProductMenu
from investment_assistant.portfolio import Portfolio, Holding


class TestSuitabilityMenu(unittest.TestCase):
    def test_saved_portfolio(self):
        portfolio = Portfolio('Demo', 'ISA', 'GBP',
                              {'ABC': Holding('ABC', 'stock', 1, 10)},
                              {'ABC': 20})
        with patch('investment_assistant.profile_menu.PROFILE_MENU.final_risk', return_value={'level': 'low'}), patch('investment_assistant.portfolio_menu.PORTFOLIO_MENU.choose', return_value=portfolio), redirect_stdout(StringIO()) as output:
            ProductMenu.show_suitability()
        self.assertIn('Above profile risk limit', output.getvalue())

    def test_unpriced(self):
        portfolio = Portfolio('Demo', 'ISA', 'GBP',
                              {'ABC': Holding('ABC', 'stock', 1, 10)})
        with patch('investment_assistant.profile_menu.PROFILE_MENU.final_risk', return_value={'level': 'low'}), patch('investment_assistant.portfolio_menu.PORTFOLIO_MENU.choose', return_value=portfolio):
            with self.assertRaisesRegex(ValueError, 'Set current prices'):
                ProductMenu.show_suitability()
