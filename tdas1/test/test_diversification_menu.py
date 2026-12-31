"""Integration testing. Tool: unittest.

Enter holdings in Portfolios and check their value from the main menu.
"""

import unittest
from unittest.mock import patch

from investment_assistant.portfolio_menu import PORTFOLIO_MENU
from tdas1.test.test_product_menu import session


class TestDiversificationMenu(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(PORTFOLIO_MENU, "portfolios", {}))

    def test_missing_and_empty_portfolios(self):
        output = session("6", "12", "1", "Demo", "ISA", "GBP", "21",
                         "12", "unknown", "12", "Demo", "0", "0")
        self.assertIn("Create a portfolio first", output)
        self.assertIn("There is no portfolio called 'unknown'", output)
        self.assertIn("This portfolio has no holdings yet", output)
        self.assertNotIn("/100", output)

    def test_repricing_moves_a_majority_to_exactly_half(self):
        output = session("6", "1", "Demo", "ISA", "GBP", "21",
                         "2", "Demo", "AAA", "stock", "2", "30", "",
                         "2", "Demo", "BBB", "fund", "1", "40", "",
                         "12", "Demo", "7", "Demo", "AAA", "20", "",
                         "12", "demo", "0", "0")
        self.assertIn("12. Diversification score", output)
        first, second = output.split("Diversification score for Demo  ")[1:]
        self.assertIn("48.00/100", first)
        self.assertIn("Largest holding  AAA  60.00%", first)
        self.assertIn("Concentration warning", first)
        self.assertIn("Valued at cost: AAA, BBB", first)
        self.assertIn("50.00/100", second)
        self.assertIn("No single symbol", second)
        self.assertIn("Valued at cost: BBB", second)
        self.assertNotIn("Concentration warning", second)

    def test_cash_and_priced_position_in_the_same_currency(self):
        output = session("6", "1", "US", "GIA", "USD", "24",
                         "6", "US", "deposit", "75",
                         "2", "US", "XYZ", "stock", "1", "20", "",
                         "7", "US", "XYZ", "25", "",
                         "12", "US", "0", "0")
        self.assertIn("37.50/100", output)
        self.assertIn("Largest holding  CASH  75.00%", output)
        self.assertNotIn("Valued at cost", output)
