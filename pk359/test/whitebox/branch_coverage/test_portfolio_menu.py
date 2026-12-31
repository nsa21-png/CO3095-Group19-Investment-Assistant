"""Portfolio menu white-box tests: branch coverage.

Tool: unittest, with coverage.py to check the result. Each decision in
portfolio_menu.py gets one test that makes it true and one that makes it
false. Together the tests take every branch of the file.

Decision  Where                      True when                  False when
D1        describe                   code has a position        no position
D2        find, match                a name matches             no name matches
D3        create, refused            create_portfolio refuses   it accepts
D4        add, no portfolios         the dict is empty          not empty
D5        add, currency answer       Enter pressed (default)    currency typed
D6        add, rate question         other supported currency   same or unknown
D7        add, refused               add_holding refuses        it accepts
D8        view, no portfolios        the dict is empty          not empty
D9        view, no holdings          a portfolio has none       it has some
D10       save, nothing to save      the dict is empty          not empty
D11       save, file name            Enter pressed (default)    a name typed
D12       save, refused              save_portfolios refuses    it accepts
D13       load, file name            Enter pressed (default)    a name typed
D14       load, replace question     portfolios exist           none exist
D15       load, answer               answer is not y            answer is y
D16       load, refused              load_portfolios refuses    it accepts
"""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant import portfolio_menu
from investment_assistant.portfolio import create_portfolio
from investment_assistant.portfolio_menu import PortfolioMenu, describe


def ask(function, answers):
    """Run a menu action with typed answers. Return its printed text."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            function()
    return output.getvalue()


class PortfolioMenuBranches(unittest.TestCase):
    """One true and one false test for each decision."""

    def setUp(self):
        self.menu = PortfolioMenu()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        before = os.getcwd()
        os.chdir(self.folder)
        self.addCleanup(os.chdir, before)

    def make(self, name="Growth"):
        """Put a GBP ISA portfolio straight into the menu."""
        create_portfolio(self.menu.portfolios, name, "ISA", "GBP", 30)
        return self.menu.portfolios[name]

    def buy(self, symbol="VUSA", currency="", extra=()):
        """Add a holding through the menu. Return the printed text."""
        answers = ["Growth", symbol, "etf", "10", "75.5", currency]
        return ask(self.menu.add, answers + list(extra))

    def test_d1_describe_with_a_position(self):
        """D1 true: expected the position added, counted from 1."""
        self.assertTrue(describe("COST_INVALID:0").endswith("1 in the file."))

    def test_d1_describe_without_a_position(self):
        """D1 false: expected the plain message only."""
        self.assertEqual("That file is empty.", describe("EMPTY_FILE"))

    def test_d2_find_a_match(self):
        """D2 true: expected the portfolio, ignoring case and spaces."""
        portfolio = self.make()
        self.assertIs(portfolio, self.menu.find("  gRoWtH "))

    def test_d2_find_no_match(self):
        """D2 false: expected a ValueError that names the portfolio."""
        self.make()
        with self.assertRaises(ValueError) as caught:
            self.menu.find("Other")
        self.assertIn("'Other'", str(caught.exception))

    def test_d2_find_in_an_empty_menu(self):
        """D2 loop run zero times: expected a ValueError."""
        with self.assertRaises(ValueError):
            self.menu.find("Growth")

    def test_d3_create_refused(self):
        """D3 true: expected the message and nothing created."""
        text = ask(self.menu.create, ["", "ISA", "GBP", "30"])
        self.assertIn("The name cannot be blank.", text)
        self.assertEqual({}, self.menu.portfolios)

    def test_d3_create_accepted(self):
        """D3 false: expected the portfolio created."""
        text = ask(self.menu.create, ["Growth", "ISA", "GBP", "30"])
        self.assertIn("Created ISA portfolio Growth in GBP.", text)

    def test_d4_add_with_no_portfolios(self):
        """D4 true: expected a ValueError before any question."""
        with self.assertRaises(ValueError):
            ask(self.menu.add, [])

    def test_d4_add_with_a_portfolio(self):
        """D4 false: expected the question list to start."""
        self.make()
        self.assertIn("Your portfolios: Growth", self.buy())

    def test_d5_default_currency(self):
        """D5 true: expected the portfolio currency, with no rate asked."""
        portfolio = self.make()
        self.buy(currency="")
        self.assertEqual(75.5, portfolio.holdings["VUSA"].average_cost)

    def test_d5_typed_currency(self):
        """D5 false: expected the typed currency to be used."""
        portfolio = self.make()
        self.buy(currency="eur", extra=["0.5"])
        self.assertEqual(37.75, portfolio.holdings["VUSA"].average_cost)

    def test_d6_rate_asked_for_another_currency(self):
        """D6 true: expected the rate to change the cost."""
        portfolio = self.make()
        self.buy(currency="USD", extra=["0.8"])
        self.assertAlmostEqual(
            60.4, portfolio.holdings["VUSA"].average_cost)

    def test_d6_no_rate_for_the_same_currency(self):
        """D6 false (same currency): expected no extra question."""
        self.make()
        self.assertIn("Added to Growth:", self.buy(currency="GBP"))

    def test_d6_no_rate_for_an_unknown_currency(self):
        """D6 false (unknown currency): expected the currency message."""
        self.make()
        self.assertIn(
            "The currency must be GBP, USD, EUR.", self.buy(currency="XYZ"))

    def test_d7_add_refused(self):
        """D7 true: expected the message and no holding."""
        portfolio = self.make()
        self.assertIn("The symbol can have", self.buy(symbol="!!"))
        self.assertEqual({}, portfolio.holdings)

    def test_d7_add_accepted(self):
        """D7 false: expected the holding line."""
        self.make()
        self.assertIn("VUSA  etf  10 units", self.buy())

    def test_d8_view_with_no_portfolios(self):
        """D8 true: expected the no portfolios message."""
        self.assertIn("no portfolios yet", ask(self.menu.view, []))

    def test_d8_view_with_portfolios(self):
        """D8 false: expected the heading of each portfolio."""
        self.make("Growth")
        self.make("Income")
        text = ask(self.menu.view, [])
        self.assertIn("Growth (ISA, GBP)", text)
        self.assertIn("Income (ISA, GBP)", text)

    def test_d9_view_without_holdings(self):
        """D9 true: expected the no holdings line."""
        self.make()
        self.assertIn("No holdings yet.", ask(self.menu.view, []))

    def test_d9_view_with_holdings(self):
        """D9 false: expected the holding line and no empty message."""
        self.make()
        self.buy()
        text = ask(self.menu.view, [])
        self.assertIn("VUSA", text)
        self.assertNotIn("No holdings yet.", text)

    def test_d10_save_with_nothing(self):
        """D10 true: expected the message and no file."""
        self.assertIn("no portfolios to save", ask(self.menu.save, []))
        self.assertEqual([], os.listdir(self.folder))

    def test_d11_save_default_name(self):
        """D11 true: expected portfolios.json."""
        self.make()
        self.assertIn("to portfolios.json.", ask(self.menu.save, [""]))
        self.assertTrue(os.path.exists("portfolios.json"))

    def test_d11_save_typed_name(self):
        """D11 false: expected the typed file name."""
        self.make()
        self.assertIn("to mine.json.", ask(self.menu.save, [" mine.json "]))
        self.assertTrue(os.path.exists("mine.json"))

    def test_d12_save_refused(self):
        """D12 true: expected the message from the error code."""
        self.make()
        text = ask(self.menu.save, ["missing/x.json"])
        self.assertIn("The folder for that file does not exist.", text)

    def test_d13_load_default_name(self):
        """D13 true: expected portfolios.json to be read."""
        self.make()
        ask(self.menu.save, [""])
        other = PortfolioMenu()
        self.assertIn("from portfolios.json.", ask(other.load, [""]))

    def test_d13_load_typed_name(self):
        """D13 false: expected the typed file to be read."""
        self.make()
        ask(self.menu.save, ["mine.json"])
        other = PortfolioMenu()
        self.assertIn("from mine.json.", ask(other.load, ["mine.json"]))

    def test_d14_d15_load_declined(self):
        """D14 true, D15 true: expected nothing loaded."""
        self.make()
        ask(self.menu.save, ["mine.json"])
        self.make("Second")
        text = ask(self.menu.load, ["mine.json", "no"])
        self.assertIn("Nothing was loaded.", text)
        self.assertEqual(["Growth", "Second"], list(self.menu.portfolios))

    def test_d15_load_confirmed(self):
        """D15 false: expected the file to replace the portfolios."""
        self.make()
        ask(self.menu.save, ["mine.json"])
        self.make("Second")
        ask(self.menu.load, ["mine.json", " Y "])
        self.assertEqual(["Growth"], list(self.menu.portfolios))

    def test_d14_false_load_with_no_portfolios(self):
        """D14 false: expected no replace question (one answer only)."""
        self.make()
        ask(self.menu.save, ["mine.json"])
        other = PortfolioMenu()
        self.assertIn("Loaded 1 portfolio(s)", ask(other.load, ["mine.json"]))

    def test_d16_load_refused(self):
        """D16 true: expected the message and the old portfolios kept."""
        text = ask(self.menu.load, ["nothing.json"])
        self.assertIn("That file does not exist.", text)
        self.assertEqual({}, self.menu.portfolios)

    def test_open_menu_uses_the_shared_menu(self):
        """open_menu: expected the shared PORTFOLIO_MENU to be shown."""
        output = io.StringIO()
        with patch("builtins.input", side_effect=["0"]):
            with redirect_stdout(output):
                portfolio_menu.open_menu()
        self.assertIn("1. Create a portfolio", output.getvalue())


if __name__ == "__main__":
    unittest.main()
