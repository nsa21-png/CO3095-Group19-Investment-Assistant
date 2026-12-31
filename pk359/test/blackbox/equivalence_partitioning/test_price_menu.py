"""Price menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked. The menu actions are "Set prices by hand" and "Load prices
from a CSV file" (PIERCY-05), options 7 and 8 of the portfolio menu, and
the latest price shown when portfolios are viewed.

Class  Input             Range                       Value        Expected
EP1    portfolios        none yet (invalid)          none         message
EP2    portfolio name    not found (invalid)         Nope         message
EP3    prices by hand    one valid price             VUSA 82.5    set
EP4    prices by hand    several valid prices        see test     all set
EP5    prices by hand    none typed (invalid)        Enter        message
EP6    prices by hand    refused by the rules        see test     message
EP7    price typed       not a number, then valid    abc, 5       asks again
EP8    CSV file          valid                       see test     set
EP9    CSV file          no symbol is held           see test     message
EP10   CSV file          error on a line             see test     line number
EP11   CSV file          not a .csv name (invalid)   p.txt        message
EP12   CSV file          blank name (invalid)        Enter        message
EP13   portfolio menu    options 7 and 8 (valid)     7, 8         ask
EP14   view              price set / not set         see test     price line
"""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import Holding, OK, create_portfolio
from investment_assistant.portfolio_menu import PortfolioMenu


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class PriceMenuClasses(unittest.TestCase):
    """At least one test for each equivalence class."""

    def setUp(self):
        self.menu = PortfolioMenu()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def make(self):
        """Put a GBP ISA called Growth, holding VUSA and AAPL, in the menu."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "ISA", "GBP", 30)
        self.assertEqual(OK, code)
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 2, 150.0)
        return portfolio

    def csv(self, text, name="prices.csv"):
        """Write a file in the test folder and return its path."""
        path = os.path.join(self.folder, name)
        with open(path, "w", newline="") as handle:
            handle.write(text)
        return path

    def test_no_portfolios(self):
        """EP1: expected a message to create a portfolio first."""
        for action in (self.menu.set_prices, self.menu.load_prices):
            with self.subTest(action=action.__name__):
                with self.assertRaises(ValueError) as caught:
                    run_with([], action)
                self.assertIn(
                    "Create a portfolio first", str(caught.exception))

    def test_portfolio_not_found(self):
        """EP2: expected a message that names the portfolio."""
        self.make()
        for action in (self.menu.set_prices, self.menu.load_prices):
            with self.subTest(action=action.__name__):
                with self.assertRaises(ValueError) as caught:
                    run_with(["Nope"], action)
                self.assertIn("Nope", str(caught.exception))

    def test_one_price_by_hand(self):
        """EP3: expected the price to be kept and 1 price set."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "vusa", "82.5", ""], self.menu.set_prices)
        self.assertEqual({"VUSA": 82.5}, portfolio.prices)
        self.assertIn("Set 1 price(s) in Growth.", output)
        self.assertIn("in GBP", output)

    def test_several_prices_by_hand(self):
        """EP4: expected every price to be kept."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "VUSA", "82.5", "aapl", "190", ""],
            self.menu.set_prices)
        self.assertEqual({"VUSA": 82.5, "AAPL": 190}, portfolio.prices)
        self.assertIn("Set 2 price(s)", output)

    def test_no_price_typed(self):
        """EP5: expected a message and nothing set."""
        portfolio = self.make()
        _, output = run_with(["Growth", "  "], self.menu.set_prices)
        self.assertIn("No prices were entered.", output)
        self.assertEqual({}, portfolio.prices)

    def test_refused_by_the_rules(self):
        """EP6: expected a plain message for each refusal, nothing set."""
        portfolio = self.make()
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 5, 1.0)
        cases = [
            (["Growth", "NOPE", "5", ""], "does not hold that symbol"),
            (["Growth", "cash", "1", ""], "Cash is always worth 1"),
            (["Growth", "vusa", "0", ""], "price must be a number above"),
            (["Growth", "vusa", "5", "VUSA", "6", ""], "appears twice"),
        ]
        for answers, message in cases:
            with self.subTest(answers=answers):
                _, output = run_with(answers, self.menu.set_prices)
                self.assertIn(message, output)
                self.assertEqual({}, portfolio.prices)

    def test_price_that_is_not_a_number(self):
        """EP7: expected the question to be asked again."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "VUSA", "abc", "5", ""], self.menu.set_prices)
        self.assertIn("Please enter a number", output)
        self.assertEqual({"VUSA": 5}, portfolio.prices)

    def test_load_a_valid_file(self):
        """EP8: expected the held symbols to be set and the rest skipped."""
        portfolio = self.make()
        path = self.csv("symbol,price\nVUSA,82.5\nXXXX,1\naapl,190\n")
        _, output = run_with(["Growth", path], self.menu.load_prices)
        self.assertEqual({"VUSA": 82.5, "AAPL": 190}, portfolio.prices)
        self.assertIn("Set 2 price(s) in Growth from", output)

    def test_load_a_file_for_symbols_that_are_not_held(self):
        """EP9: expected a message that no price was set."""
        portfolio = self.make()
        path = self.csv("symbol,price\nXXXX,1\n")
        _, output = run_with(["Growth", path], self.menu.load_prices)
        self.assertIn("no prices for what Growth holds", output)
        self.assertEqual({}, portfolio.prices)

    def test_error_in_a_line_of_the_file(self):
        """EP10: expected the message and the line number."""
        portfolio = self.make()
        path = self.csv("symbol,price\nVUSA,82.5\nAAPL,abc\n")
        _, output = run_with(["Growth", path], self.menu.load_prices)
        self.assertIn("The price must be a number above zero.", output)
        self.assertIn("This is on line 3 of the file.", output)
        self.assertNotIn("portfolio 4", output)
        self.assertEqual({}, portfolio.prices)

    def test_file_that_is_not_csv(self):
        """EP11: expected a message about the .csv ending."""
        self.make()
        _, output = run_with(
            ["Growth", self.csv("symbol,price\n", "p.txt")],
            self.menu.load_prices)
        self.assertIn("must end in .csv", output)

    def test_blank_file_name(self):
        """EP12: expected a message to type a file name."""
        self.make()
        _, output = run_with(["Growth", ""], self.menu.load_prices)
        self.assertIn("Type a file name.", output)

    def test_options_seven_and_eight_of_the_menu(self):
        """EP13: expected both actions to be offered and to work."""
        portfolio = self.make()
        path = self.csv("symbol,price\nAAPL,190\n")
        _, output = run_with(
            ["7", "Growth", "VUSA", "82.5", "", "8", "Growth", path, "0"],
            self.menu.open)
        self.assertIn("7. Set prices by hand", output)
        self.assertIn("8. Load prices from a CSV file", output)
        self.assertEqual({"VUSA": 82.5, "AAPL": 190}, portfolio.prices)

    def test_view_shows_the_latest_price_only_when_it_is_set(self):
        """EP14: expected a price line for VUSA and none for AAPL."""
        portfolio = self.make()
        portfolio.prices["VUSA"] = 1234.5
        _, output = run_with([], self.menu.view)
        self.assertEqual(1, output.count("latest price"))
        self.assertIn("latest price 1,234.50", output)


if __name__ == "__main__":
    unittest.main()
