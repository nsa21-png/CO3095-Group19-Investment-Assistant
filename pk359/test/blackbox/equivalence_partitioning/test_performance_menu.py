"""Performance menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked. The menu action is "Show performance" (PIERCY-06), option 9
of the portfolio menu.

Class  Input             Range                       Value        Expected
EP1    portfolios        none yet (invalid)          none         message
EP2    portfolio name    not found (invalid)         Nope         message
EP3    portfolio         no holdings (invalid)       see test     message
EP4    portfolio         all holdings priced         see test     full table
EP5    portfolio         some holdings not priced    see test     star and note
EP6    portfolio         no price set at all         see test     no best line
EP7    holding           cost of 0                   see test     n/a percent
EP8    portfolio menu    option 9 (valid)            9            asks name
EP9    percent_text      a number, None              12.5, None   text, n/a
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import Holding, OK, create_portfolio
from investment_assistant.portfolio_menu import PortfolioMenu, percent_text


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class PerformanceMenuClasses(unittest.TestCase):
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
            run_with([], self.menu.performance)
        self.assertIn("Create a portfolio first", str(caught.exception))

    def test_portfolio_not_found(self):
        """EP2: expected a message that names the portfolio."""
        self.make()
        with self.assertRaises(ValueError) as caught:
            run_with(["Nope"], self.menu.performance)
        self.assertIn("Nope", str(caught.exception))

    def test_portfolio_with_no_holdings(self):
        """EP3: expected a plain message."""
        self.make()
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("This portfolio has no holdings yet.", output)

    def test_every_holding_priced(self):
        """EP4: expected one line for each holding, the totals and the
        best and worst."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        portfolio.holdings["AAPL"] = Holding("AAPL", "stock", 2, 150.0)
        portfolio.holdings["CASH"] = Holding("CASH", "cash", 50, 1.0)
        portfolio.prices.update({"VUSA": 12.0, "AAPL": 120.0})
        _, output = run_with(["growth"], self.menu.performance)
        self.assertIn("Growth performance (GBP)", output)
        self.assertIn("AAPL", output)
        self.assertIn("240.00", output)
        self.assertIn("-60.00", output)
        self.assertIn("-20.00%", output)
        self.assertIn("58.5%", output)
        self.assertIn(
            "Total cost 450.00, value 410.00, gain -40.00 (-8.89%)", output)
        self.assertIn("Best: VUSA. Worst: AAPL.", output)
        self.assertNotIn("No price set", output)
        self.assertNotIn("*", output)

    def test_a_holding_that_is_not_priced(self):
        """EP5: expected a star on the symbol and a note."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        portfolio.holdings["GILT"] = Holding("GILT", "bond", 5, 100.0)
        portfolio.prices["VUSA"] = 12.0
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("GILT*", output)
        self.assertIn("* No price set, so valued at cost: GILT", output)

    def test_no_price_set_at_all(self):
        """EP6: expected no best and worst line."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertNotIn("Best:", output)
        self.assertIn("gain 0.00 (0.00%)", output)

    def test_a_cost_of_zero_has_no_percentage(self):
        """EP7: expected n/a."""
        portfolio = self.make()
        portfolio.holdings["GIFT"] = Holding("GIFT", "stock", 2, 0.0)
        portfolio.prices["GIFT"] = 5.0
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("n/a", output)
        self.assertIn("(n/a)", output)

    def test_option_nine_of_the_menu(self):
        """EP8: expected the name to be asked and the table to show."""
        portfolio = self.make()
        portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 10, 10.0)
        _, output = run_with(["9", "Growth", "0"], self.menu.open)
        self.assertIn("9. Show performance", output)
        self.assertIn("Growth performance (GBP)", output)

    def test_percent_text(self):
        """EP9: expected 2 decimal places, or n/a."""
        self.assertEqual("12.50%", percent_text(12.5))
        self.assertEqual("-0.01%", percent_text(-0.01))
        self.assertEqual("1,234.00%", percent_text(1234))
        self.assertEqual("n/a", percent_text(None))


if __name__ == "__main__":
    unittest.main()
