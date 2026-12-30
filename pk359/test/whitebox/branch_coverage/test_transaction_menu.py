"""Transaction menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Function under
test: PortfolioMenu.record (PIERCY-04). Every decision is made true and
false at least once.

Decision                                          True    False
D1  no portfolios yet                             A1      A2
D2  kind is buy, sell or dividend (symbol asked)  A4      A7
D3  kind is buy (asset type asked)                A4      A5
D4  kind is buy or sell (quantity asked)          A4      A7
D5  kind is buy (price and currency asked)        A4      A5
D6  currency is foreign (rate asked)              A6      A4
D7  kind is dividend, deposit or withdrawal       A7      A4
D8  the transaction is refused                    A3, A8  A4
"""

import io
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


class TestBranches(unittest.TestCase):
    """One test for each numbered case."""

    def setUp(self):
        self.menu = PortfolioMenu()

    def make(self):
        """Put a GBP ISA called Growth, holding VUSA, into the menu."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "ISA", "GBP", 30)
        self.assertEqual(OK, code)
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        return portfolio

    def test_a1_no_portfolios(self):
        """D1 true."""
        with self.assertRaises(ValueError):
            run_with([], self.menu.record)

    def test_a2_portfolio_not_found(self):
        """D1 false, then the lookup of the name fails."""
        self.make()
        with self.assertRaises(ValueError):
            run_with(["Nope"], self.menu.record)

    def test_a3_kind_that_does_not_exist(self):
        """D2, D3, D4, D5 and D7 false, D8 true (TYPE_INVALID)."""
        self.make()
        _, output = run_with(["Growth", "gift"], self.menu.record)
        self.assertIn("The transaction must be buy, sell", output)

    def test_a4_buy_in_the_portfolio_currency(self):
        """D2, D3, D4, D5 true. D6, D7 and D8 false."""
        portfolio = self.make()
        run_with(
            ["Growth", "buy", "AAPL", "stock", "1", "5", ""],
            self.menu.record)
        self.assertEqual(5, portfolio.holdings["AAPL"].average_cost)

    def test_a5_sell(self):
        """D2 and D4 true. D3, D5, D7 and D8 false."""
        portfolio = self.make()
        run_with(["Growth", "sell", "VUSA", "3"], self.menu.record)
        self.assertEqual(7, portfolio.holdings["VUSA"].quantity)

    def test_a6_buy_in_a_foreign_currency(self):
        """D6 true."""
        portfolio = self.make()
        run_with(
            ["Growth", "buy", "AAPL", "stock", "1", "5", "EUR", "0.5"],
            self.menu.record)
        self.assertEqual(2.5, portfolio.holdings["AAPL"].average_cost)

    def test_a6_buy_in_an_unsupported_currency(self):
        """D6 false because the currency is not supported."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "buy", "AAPL", "stock", "1", "5", "JPY"],
            self.menu.record)
        self.assertIn("The currency must be", output)
        self.assertNotIn("AAPL", portfolio.holdings)

    def test_a7_dividend(self):
        """D2 and D7 true, D3 and D4 false."""
        portfolio = self.make()
        run_with(["Growth", "dividend", "VUSA", "2"], self.menu.record)
        self.assertEqual(2, portfolio.holdings["CASH"].quantity)

    def test_a7_deposit(self):
        """D2 false, D7 true."""
        portfolio = self.make()
        run_with(["Growth", "deposit", "9"], self.menu.record)
        self.assertEqual(9, portfolio.holdings["CASH"].quantity)

    def test_a8_refused(self):
        """D8 true."""
        _, output = run_with(
            ["Growth", "sell", "VUSA", "11"], self.run_after_make)
        self.assertIn("You hold fewer units than that.", output)

    def run_after_make(self):
        """Make the portfolio, then record the answers given to input."""
        self.make()
        self.menu.record()


if __name__ == "__main__":
    unittest.main()
