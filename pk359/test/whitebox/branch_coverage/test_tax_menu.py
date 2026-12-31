"""Tax menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: PortfolioMenu.record_dated, PortfolioMenu.tax_report and
tax_report_lines (PIERCY-07). Every decision is made true and false at
least once.

Decision                                          True    False
D1  the kind is not sell or dividend              A1      A2
D2  the kind is sell                              A2      A3
D3  the portfolio refuses the record              A4      A2
D4  the report cannot be made                     B1      B2
D5  there are sales                               B2      B3
D6  (loop) there is another sale row              B2      B2
D7  there are dividends                           B2      B4
D8  (loop) there is another dividend row          B2      B2
D9  the account is not taxable                    B5      B2
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import (
    Holding, OK, create_portfolio, record_dated_transaction,
    tax_year_report)
from investment_assistant.portfolio_menu import (
    PortfolioMenu, tax_report_lines)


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
        code, self.portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "GIA", "GBP", 30)
        self.assertEqual(OK, code)
        self.portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 8.0)

    def record(self, *transactions):
        """Record the sales and dividends straight into the portfolio."""
        for transaction in transactions:
            self.assertEqual(
                OK, record_dated_transaction(self.portfolio, transaction)[0])

    def test_a1_kind_that_is_not_dated(self):
        """D1 true."""
        _, output = run_with(["Growth", "deposit"], self.menu.record_dated)
        self.assertIn("Only a sale (sell) or a dividend", output)

    def test_a2_a_sale(self):
        """D1 false; D2 true; D3 false."""
        _, output = run_with(
            ["Growth", "sell", "2026-05-01", "VUSA", "4", "12"],
            self.menu.record_dated)
        self.assertIn("Recorded the sell", output)

    def test_a3_a_dividend(self):
        """D2 false; D3 false."""
        _, output = run_with(
            ["Growth", "dividend", "2026-05-01", "VUSA", "3"],
            self.menu.record_dated)
        self.assertIn("Recorded the dividend", output)

    def test_a4_a_record_that_is_refused(self):
        """D3 true."""
        _, output = run_with(
            ["Growth", "dividend", "2026-05-01", "VUSA", "0"],
            self.menu.record_dated)
        self.assertNotIn("Recorded", output)
        self.assertEqual([], self.portfolio.transactions)

    def test_b1_a_report_that_cannot_be_made(self):
        """D4 true."""
        _, output = run_with(["Growth", "never"], self.menu.tax_report)
        self.assertIn("The tax year must be", output)

    def test_b2_sales_and_dividends(self):
        """D4 false; D5 true; D6 true and false; D7 true; D8 true and
        false; D9 false."""
        self.record(
            {"type": "sell", "date": "2026-05-01", "symbol": "VUSA",
             "quantity": 1, "price": 12.0},
            {"type": "sell", "date": "2026-05-02", "symbol": "VUSA",
             "quantity": 1, "price": 7.0},
            {"type": "dividend", "date": "2026-06-01", "symbol": "VUSA",
             "amount": 2.0},
            {"type": "dividend", "date": "2026-06-02", "symbol": "VUSA",
             "amount": 3.0})
        _, output = run_with(["Growth", "2026"], self.menu.tax_report)
        self.assertEqual(2, output.count("2026-05-0"))
        self.assertEqual(2, output.count("2026-06-0"))
        self.assertNotIn("tax-free", output)

    def test_b3_no_sales(self):
        """D5 false."""
        self.record({"type": "dividend", "date": "2026-06-01",
                     "symbol": "VUSA", "amount": 2.0})
        _, report = tax_year_report(self.portfolio, 2026)
        self.assertIn("No sales in this tax year.",
                      tax_report_lines("Growth", report))

    def test_b4_no_dividends(self):
        """D7 false."""
        self.record({"type": "sell", "date": "2026-05-01",
                     "symbol": "VUSA", "quantity": 1, "price": 12.0})
        _, report = tax_year_report(self.portfolio, 2026)
        self.assertIn("No dividends in this tax year.",
                      tax_report_lines("Growth", report))

    def test_b5_an_account_that_is_not_taxable(self):
        """D9 true."""
        self.portfolio.account_type = "SIPP"
        self.record({"type": "dividend", "date": "2026-06-01",
                     "symbol": "VUSA", "amount": 2.0})
        _, report = tax_year_report(self.portfolio, 2026)
        self.assertIn("SIPP accounts are tax-free in this program, so this "
                      "is for your records only.",
                      tax_report_lines("Growth", report))


if __name__ == "__main__":
    unittest.main()
