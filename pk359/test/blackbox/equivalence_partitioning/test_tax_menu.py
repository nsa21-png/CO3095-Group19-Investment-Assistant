"""Tax menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked. The menu actions are "Record a sale or dividend with a
date" (option 10) and "Show a tax-year report" (option 11) of the portfolio
menu (PIERCY-07).

Class  Input             Range                       Value        Expected
EP1    portfolios        none yet (invalid)          none         message
EP2    portfolio name    not found (invalid)         Nope         message
EP3    kind              not sell or dividend        buy          message
EP4    sale              valid                       see test     recorded
EP5    dividend          valid                       see test     cash line
EP6    date              not a real date             2026-02-30   message
EP7    sale price        0 or less                   0            message
EP8    symbol            not held                    AAPL         message
EP9    quantity          not a number                abc          asks again
EP10   tax year          not valid                   2026/99      message
EP11   tax year          nothing recorded in it      2025         message
EP12   report            sales and dividends         see test     tables
EP13   report            only dividends              see test     no sales
EP14   report            only sales                  see test     no dividends
EP15   account           ISA, SIPP, JISA             ISA          tax-free
EP16   account           GIA                         GIA          no note
EP17   portfolio menu    options 10 and 11 (valid)   10, 11       asks name
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import (
    Holding, OK, create_portfolio, record_dated_transaction)
from investment_assistant.portfolio_menu import PortfolioMenu


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class TaxMenuClasses(unittest.TestCase):
    """At least one test for each equivalence class."""

    def setUp(self):
        self.menu = PortfolioMenu()

    def make(self, account="GIA"):
        """Put a GBP portfolio called Growth with 10 VUSA at 8.00 in."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, "Growth", account, "GBP",
            10 if account == "JISA" else 30)
        self.assertEqual(OK, code)
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)
        return portfolio

    def record(self, portfolio, **transaction):
        """Record a sale or dividend straight into the portfolio."""
        self.assertEqual(
            OK, record_dated_transaction(portfolio, transaction)[0])

    def test_no_portfolios(self):
        """EP1: expected a message to create a portfolio first."""
        for action in (self.menu.record_dated, self.menu.tax_report):
            with self.assertRaises(ValueError) as caught:
                run_with([], action)
            self.assertIn("Create a portfolio first", str(caught.exception))

    def test_portfolio_not_found(self):
        """EP2: expected a message that names the portfolio."""
        self.make()
        for action in (self.menu.record_dated, self.menu.tax_report):
            with self.assertRaises(ValueError) as caught:
                run_with(["Nope"], action)
            self.assertIn("Nope", str(caught.exception))

    def test_kind_that_is_not_sell_or_dividend(self):
        """EP3: expected a message, and nothing is recorded."""
        portfolio = self.make()
        _, output = run_with(["Growth", "buy"], self.menu.record_dated)
        self.assertIn("Only a sale (sell) or a dividend", output)
        self.assertEqual([], portfolio.transactions)

    def test_a_valid_sale(self):
        """EP4: expected the date and the holding that is left."""
        portfolio = self.make()
        _, output = run_with(
            ["growth", "SELL", "2026-05-01", "vusa", "4", "12"],
            self.menu.record_dated)
        self.assertIn("Recorded the sell of 2026-05-01 in Growth:", output)
        self.assertIn("VUSA  etf  6 units at average cost 8.00", output)
        self.assertEqual(1, len(portfolio.transactions))

    def test_a_valid_dividend(self):
        """EP5: expected the cash holding."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "dividend", "2027-01-15", "VUSA", "12.5"],
            self.menu.record_dated)
        self.assertIn("Recorded the dividend of 2027-01-15", output)
        self.assertIn("CASH  cash  12.5 units", output)
        self.assertEqual(12.5, portfolio.transactions[0]["amount"])

    def test_a_date_that_is_not_real(self):
        """EP6: expected a plain message."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "sell", "2026-02-30", "VUSA", "4", "12"],
            self.menu.record_dated)
        self.assertIn("The date must be a real date written as YYYY-MM-DD",
                      output)
        self.assertEqual([], portfolio.transactions)

    def test_a_price_of_zero(self):
        """EP7: expected a message about the price."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "sell", "2026-05-01", "VUSA", "4", "0"],
            self.menu.record_dated)
        self.assertIn("price", output.lower())
        self.assertEqual([], portfolio.transactions)

    def test_a_symbol_that_is_not_held(self):
        """EP8: expected a message."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "sell", "2026-05-01", "AAPL", "4", "12"],
            self.menu.record_dated)
        self.assertIn("does not hold that symbol", output)
        self.assertEqual([], portfolio.transactions)

    def test_a_quantity_that_is_not_a_number(self):
        """EP9: expected the question to be asked again."""
        portfolio = self.make()
        _, output = run_with(
            ["Growth", "sell", "2026-05-01", "VUSA", "abc", "4", "12"],
            self.menu.record_dated)
        self.assertIn("Please enter a number, such as 5.", output)
        self.assertEqual(4, portfolio.transactions[0]["quantity"])

    def test_a_tax_year_that_is_not_valid(self):
        """EP10: expected a message about how to write the tax year."""
        self.make()
        _, output = run_with(["Growth", "2026/99"], self.menu.tax_report)
        self.assertIn("The tax year must be the year it starts in", output)

    def test_a_tax_year_with_nothing_recorded(self):
        """EP11: expected a plain message."""
        portfolio = self.make()
        self.record(portfolio, type="sell", date="2026-05-01",
                    symbol="VUSA", quantity=4, price=12.0)
        _, output = run_with(["Growth", "2025"], self.menu.tax_report)
        self.assertIn("No sales or dividends are recorded in that tax year.",
                      output)

    def test_sales_and_dividends(self):
        """EP12: expected both tables, the totals and the tax year."""
        portfolio = self.make()
        portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 5, 100.0)
        self.record(portfolio, type="sell", date="2026-05-01",
                    symbol="VUSA", quantity=4, price=12.0)
        self.record(portfolio, type="sell", date="2026-11-01",
                    symbol="AAPL", quantity=5, price=90.0)
        self.record(portfolio, type="dividend", date="2027-01-15",
                    symbol="VUSA", amount=1234.5)
        _, output = run_with(["Growth", "2026/27"], self.menu.tax_report)
        self.assertIn(
            "Growth tax year 2026/27 (2026-04-06 to 2027-04-05, GBP)",
            output)
        self.assertIn("48.00", output)
        self.assertIn("-50.00", output)
        self.assertIn("Gains 16.00, losses 50.00, net gain -34.00", output)
        self.assertIn("1,234.50", output)
        self.assertIn("Dividends in total 1,234.50", output)

    def test_only_dividends(self):
        """EP13: expected a line that says there are no sales."""
        portfolio = self.make()
        self.record(portfolio, type="dividend", date="2027-01-15",
                    symbol="VUSA", amount=5.0)
        _, output = run_with(["Growth", "2026"], self.menu.tax_report)
        self.assertIn("No sales in this tax year.", output)
        self.assertIn("Dividends in total 5.00", output)

    def test_only_sales(self):
        """EP14: expected a line that says there are no dividends."""
        portfolio = self.make()
        self.record(portfolio, type="sell", date="2026-05-01",
                    symbol="VUSA", quantity=4, price=12.0)
        _, output = run_with(["Growth", "2026"], self.menu.tax_report)
        self.assertIn("No dividends in this tax year.", output)
        self.assertIn("Gains 16.00, losses 0.00, net gain 16.00", output)

    def test_a_wrapper_account_is_tax_free(self):
        """EP15: expected the note, for each wrapper."""
        for account in ("ISA", "SIPP", "JISA"):
            with self.subTest(account=account):
                self.menu = PortfolioMenu()
                portfolio = self.make(account)
                self.record(portfolio, type="dividend", date="2026-06-01",
                            symbol="VUSA", amount=5.0)
                _, output = run_with(["Growth", "2026"],
                                     self.menu.tax_report)
                self.assertIn(
                    f"{account} accounts are tax-free in this program",
                    output)

    def test_a_gia_has_no_tax_free_note(self):
        """EP16: expected no note."""
        portfolio = self.make("GIA")
        self.record(portfolio, type="dividend", date="2026-06-01",
                    symbol="VUSA", amount=5.0)
        _, output = run_with(["Growth", "2026"], self.menu.tax_report)
        self.assertNotIn("tax-free", output)

    def test_options_ten_and_eleven_of_the_menu(self):
        """EP17: expected the name to be asked and the result to show."""
        portfolio = self.make()
        _, output = run_with(
            ["10", "Growth", "dividend", "2027-01-15", "VUSA", "5",
             "11", "Growth", "2026", "0"], self.menu.open)
        self.assertIn("10. Record a sale or dividend with a date", output)
        self.assertIn("11. Show a tax-year report", output)
        self.assertIn("Dividends in total 5.00", output)
        self.assertEqual(1, len(portfolio.transactions))


if __name__ == "__main__":
    unittest.main()
