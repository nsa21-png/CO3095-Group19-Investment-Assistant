"""Transaction menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked. The menu action is "Record a transaction" (PIERCY-04),
option 6 of the portfolio menu.

Class  Input             Range                       Value        Expected
EP1    portfolios        none yet (invalid)          none         message
EP2    portfolio name    not found (invalid)         Nope         message
EP3    transaction       buy, valid                  see test     recorded
EP4    transaction       buy in a foreign currency   USD, 0.8     recorded
EP5    transaction       sell, valid                 see test     recorded
EP6    transaction       dividend, valid             see test     cash up
EP7    transaction       deposit, valid              see test     cash up
EP8    transaction       withdrawal, valid           see test     cash down
EP9    transaction       a kind that does not exist  gift         message
EP10   transaction       refused by the rules        see test     message
EP11   transaction       sell all of a holding       see test     0 units
EP12   portfolio menu    option 6 (valid)            6            asks name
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


class TransactionMenuClasses(unittest.TestCase):
    """At least one test for each equivalence class."""

    def setUp(self):
        self.menu = PortfolioMenu()

    def make(self):
        """Put a GBP ISA called Growth straight into the menu."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "ISA", "GBP", 30)
        self.assertEqual(OK, code)
        return portfolio

    def test_no_portfolios(self):
        """EP1: expected a message to create a portfolio first."""
        with self.assertRaises(ValueError) as caught:
            run_with([], self.menu.record)
        self.assertIn("Create a portfolio first", str(caught.exception))

    def test_portfolio_not_found(self):
        """EP2: expected a message that names the portfolio."""
        self.make()
        with self.assertRaises(ValueError) as caught:
            run_with(["Nope"], self.menu.record)
        self.assertIn("Nope", str(caught.exception))

    def test_buy(self):
        """EP3: expected the holding line and 4 units."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "buy", "vusa", "etf", "4", "12.5", ""],
            self.menu.record)
        self.assertEqual(4, portfolio.holdings["VUSA"].quantity)
        self.assertIn("Recorded the buy in Growth", output)
        self.assertIn("VUSA  etf  4 units at average cost 12.50", output)

    def test_buy_in_a_foreign_currency(self):
        """EP4: expected the cost to be the price times the rate."""
        portfolio = self.make()
        run_with(
            ["Growth", "buy", "AAPL", "stock", "2", "100", "usd", "0.8"],
            self.menu.record)
        self.assertEqual(80.0, portfolio.holdings["AAPL"].average_cost)

    def test_sell(self):
        """EP5: expected 6 units left."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        _, output = run_with(
            ["Growth", "sell", "VUSA", "4"], self.menu.record)
        self.assertEqual(6, portfolio.holdings["VUSA"].quantity)
        self.assertIn("Recorded the sell in Growth", output)

    def test_dividend(self):
        """EP6: expected the dividend to appear as cash."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        run_with(["Growth", "dividend", "VUSA", "7.5"], self.menu.record)
        self.assertEqual(7.5, portfolio.holdings["CASH"].quantity)

    def test_deposit(self):
        """EP7: expected 100 of cash."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "deposit", "100"], self.menu.record)
        self.assertEqual(100, portfolio.holdings["CASH"].quantity)
        self.assertIn("CASH  cash  100 units at average cost 1.00", output)

    def test_withdrawal(self):
        """EP8: expected 60 of cash left."""
        portfolio = self.make()
        run_with(["Growth", "deposit", "100"], self.menu.record)
        run_with(["Growth", "withdrawal", "40"], self.menu.record)
        self.assertEqual(60, portfolio.holdings["CASH"].quantity)

    def test_kind_that_does_not_exist(self):
        """EP9: expected the list of kinds."""
        self.make()
        _, output = run_with(["Growth", "gift"], self.menu.record)
        self.assertIn("buy, sell, dividend, deposit, withdrawal", output)

    def test_refused_by_the_rules(self):
        """EP10: expected a plain message and no change."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "withdrawal", "5"], self.menu.record)
        self.assertIn("There is not enough cash for that.", output)
        self.assertEqual({}, portfolio.holdings)

    def test_sell_all_of_a_holding(self):
        """EP11: expected the holding line with 0 units and no holding."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        _, output = run_with(
            ["Growth", "sell", "VUSA", "10"], self.menu.record)
        self.assertIn("0 units", output)
        self.assertEqual({}, portfolio.holdings)

    def test_option_six_of_the_menu(self):
        """EP12: expected the transaction question to be asked."""
        self.make()
        _, output = run_with(
            ["6", "Growth", "deposit", "5", "0"], self.menu.open)
        self.assertIn("Record a transaction", output)
        self.assertIn("Recorded the deposit in Growth", output)


if __name__ == "__main__":
    unittest.main()
