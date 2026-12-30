"""Price menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: PortfolioMenu.choose, set_prices, load_prices (PIERCY-05) and the
new price lines in view and describe. Every decision is made true and false
at least once.

Decision                                          True    False
D1  no portfolios yet (choose)                    A1      A2
D2  the symbol typed is blank (set_prices)        A4      A3
D3  no prices were typed                          A4      A3
D4  update_prices refuses                         A5      A3
D5  load_prices_csv refuses                       A7      A6
D6  the file set no prices (count is 0)           A8      A6
D7  the holding has a latest price (view)         A9      A10
D8  the code ends in a number (describe)          A11     A12
D9  that number is a line (counted = "line")      A11     A13
"""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import Holding, OK, create_portfolio
from investment_assistant.portfolio_menu import PortfolioMenu, describe


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class TestBranches(unittest.TestCase):
    """One test for each numbered case."""

    def setUp(self):
        self.menu = PortfolioMenu()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)

    def make(self):
        """Put a GBP ISA called Growth, holding VUSA, into the menu."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "ISA", "GBP", 30)
        self.assertEqual(OK, code)
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        return portfolio

    def csv(self, text):
        """Write a CSV file in the test folder and return its path."""
        path = os.path.join(self.folder, "p.csv")
        with open(path, "w", newline="") as handle:
            handle.write(text)
        return path

    def test_a1_no_portfolios(self):
        """D1 true."""
        with self.assertRaises(ValueError):
            run_with([], self.menu.choose)

    def test_a2_portfolio_found(self):
        """D1 false."""
        portfolio = self.make()
        result, _ = run_with(["growth"], self.menu.choose)
        self.assertIs(portfolio, result)

    def test_a3_prices_are_set(self):
        """D2 false (twice), then D2 true; D3 false; D4 false."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "VUSA", "5", "", ], self.menu.set_prices)
        self.assertEqual({"VUSA": 5}, portfolio.prices)
        self.assertIn("Set 1 price(s)", output)

    def test_a4_no_prices_typed(self):
        """D2 true on the first question; D3 true."""
        portfolio = self.make()
        _, output = run_with(["Growth", ""], self.menu.set_prices)
        self.assertIn("No prices were entered.", output)
        self.assertEqual({}, portfolio.prices)

    def test_a5_update_refused(self):
        """D4 true."""
        self.make()
        _, output = run_with(
            ["Growth", "ZZZ", "5", ""], self.menu.set_prices)
        self.assertIn("does not hold that symbol", output)

    def test_a6_file_loaded(self):
        """D5 false; D6 false."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", self.csv("symbol,price\nVUSA,9\n")],
            self.menu.load_prices)
        self.assertEqual({"VUSA": 9}, portfolio.prices)
        self.assertIn("Set 1 price(s) in Growth from", output)

    def test_a7_file_refused(self):
        """D5 true."""
        self.make()
        _, output = run_with(
            ["Growth", os.path.join(self.folder, "none.csv")],
            self.menu.load_prices)
        self.assertIn("That file does not exist.", output)

    def test_a8_file_without_a_held_symbol(self):
        """D5 false; D6 true."""
        self.make()
        _, output = run_with(
            ["Growth", self.csv("symbol,price\nZZZ,9\n")],
            self.menu.load_prices)
        self.assertIn("no prices for what Growth holds", output)

    def test_a9_view_with_a_price(self):
        """D7 true."""
        portfolio = self.make()
        portfolio.prices["VUSA"] = 82.5
        _, output = run_with([], self.menu.view)
        self.assertIn("latest price 82.50", output)

    def test_a10_view_without_a_price(self):
        """D7 false."""
        self.make()
        _, output = run_with([], self.menu.view)
        self.assertNotIn("latest price", output)

    def test_a11_code_with_a_line_number(self):
        """D8 true; D9 true."""
        self.assertEqual(
            "The price must be a number above zero. "
            "This is on line 3 of the file.",
            describe("PRICE_INVALID:3", "line"))

    def test_a12_code_without_a_number(self):
        """D8 false."""
        self.assertEqual(
            "The price must be a number above zero.",
            describe("PRICE_INVALID"))

    def test_a13_code_with_a_portfolio_number(self):
        """D8 true; D9 false."""
        self.assertEqual(
            "The name cannot be blank. This is portfolio 3 in the file.",
            describe("NAME_EMPTY:2"))


if __name__ == "__main__":
    unittest.main()
