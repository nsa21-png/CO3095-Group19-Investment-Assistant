"""Rebalancing menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: PortfolioMenu.rebalance and rebalancing_lines (PIERCY-09). Every
decision is made true and false at least once.

Decision                                          True    False
D1  the targets text cannot be read               A1      A2
D2  the trades cannot be worked out               A2      A3
D3  no trade is suggested                         B1      B2
D4  (loop) there is another trade                 B2      B2
D5  buys are more than sells (net cash above 0)   B4      B2
D6  sells are more than buys (net cash below 0)   B3      B2
D7  some holdings have no price                   B5      B2
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import (
    Holding, OK, create_portfolio, suggest_rebalancing)
from investment_assistant.portfolio_menu import (
    PortfolioMenu, rebalancing_lines)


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
        holdings = self.portfolio.holdings
        holdings["VUSA"] = Holding("VUSA", "etf", 50, 10.0)
        holdings["GILT"] = Holding("GILT", "bond", 30, 10.0)
        holdings["CASH"] = Holding("CASH", "cash", 200, 1.0)
        self.portfolio.prices["VUSA"] = 10.0
        self.portfolio.prices["GILT"] = 10.0

    def lines(self, targets, gap=0, smallest=0):
        """Return the lines of text for the portfolio."""
        code, report = suggest_rebalancing(
            self.portfolio, targets, gap, smallest)
        self.assertEqual(OK, code)
        return rebalancing_lines("Growth", report)

    def test_a1_targets_that_cannot_be_read(self):
        """D1 true."""
        _, output = run_with(["Growth", "etf"], self.menu.rebalance)
        self.assertIn("Write the targets like this", output)
        self.assertNotIn("suggested trades", output)

    def test_a2_trades_that_cannot_be_worked_out(self):
        """D1 false; D2 true (a bad gap, and a bad smallest trade)."""
        _, output = run_with(["Growth", "etf=100", "51", "0"],
                             self.menu.rebalance)
        self.assertIn("The allowed gap must be a number from 0 to 50.",
                      output)
        _, output = run_with(["Growth", "etf=100", "0", "-1"],
                             self.menu.rebalance)
        self.assertIn("The smallest trade must be a number from 0 up.",
                      output)

    def test_a3_trades_that_are_shown(self):
        """D2 false."""
        _, output = run_with(
            ["Growth", "etf=40, bond=30, cash=30", "0", "0"],
            self.menu.rebalance)
        self.assertIn("Growth suggested trades (GBP, total value "
                      "1,000.00)", output)

    def test_b1_no_trade(self):
        """D3 true; D4 not reached."""
        lines = self.lines({"etf": 50, "bond": 30, "cash": 20})
        self.assertEqual(
            "No trades to suggest. Every type is within the allowed gap, "
            "or needs a trade smaller than the smallest trade.", lines[1])
        self.assertFalse(any("Sell in total" in line for line in lines))

    def test_b2_trades_with_the_same_amount_sold_and_bought(self):
        """D3 false; D4 true and false; D5 false; D6 false; D7 false."""
        lines = self.lines({"etf": 40, "bond": 30, "cash": 30})
        self.assertEqual(
            ["  Action Type            Amount          Now         Goal",
             "  Sell   etf             100.00       500.00       400.00",
             "  Buy    cash            100.00       200.00       300.00",
             "Sell in total 100.00, buy in total 100.00",
             "These are suggestions only. Nothing has been changed."],
            lines[1:])

    def test_b3_more_sold_than_bought(self):
        """D6 true."""
        lines = self.lines({"etf": 54, "bond": 33, "cash": 13}, 5)
        self.assertIn("70.00 is left over after these trades.", lines)
        self.assertFalse(any("more cash" in line for line in lines))

    def test_b4_more_bought_than_sold(self):
        """D5 true."""
        lines = self.lines({"etf": 55, "bond": 28, "cash": 17}, 3)
        self.assertIn(
            "You need 50.00 more cash than these sales bring in.", lines)
        self.assertFalse(any("left over" in line for line in lines))

    def test_b5_holdings_with_no_price(self):
        """D7 true."""
        del self.portfolio.prices["GILT"]
        lines = self.lines({"etf": 50, "bond": 30, "cash": 20})
        self.assertEqual("No price set, so valued at cost: GILT", lines[-2])
        self.assertEqual(
            "These are suggestions only. Nothing has been changed.",
            lines[-1])


if __name__ == "__main__":
    unittest.main()
