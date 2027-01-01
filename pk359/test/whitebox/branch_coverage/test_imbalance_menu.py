"""Balance menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: PortfolioMenu.imbalance and imbalance_lines (PIERCY-08). Every
decision is made true and false at least once.

Decision                                          True    False
D1  the targets text cannot be read               A1      A2
D2  the balance cannot be worked out              A2      A3
D3  (loop) there is another row                   B1      B1
D4  the row has no target (in the note)           B2      B1
D5  a type is out of balance                      B1      B3
D6  (loop) there is another out-of-balance row    B1      B1
D7  some holdings have no price                   B4      B1
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import (
    Holding, OK, create_portfolio, detect_imbalance)
from investment_assistant.portfolio_menu import (
    PortfolioMenu, imbalance_lines)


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

    def report(self, targets, gap=5):
        """Return the report of the portfolio."""
        code, report = detect_imbalance(self.portfolio, targets, gap)
        self.assertEqual(OK, code)
        return report

    def test_a1_targets_that_cannot_be_read(self):
        """D1 true."""
        _, output = run_with(["Growth", "etf"], self.menu.imbalance)
        self.assertIn("Write the targets like this", output)
        self.assertNotIn("balance against targets", output)

    def test_a2_a_balance_that_cannot_be_worked_out(self):
        """D1 false; D2 true."""
        _, output = run_with(["Growth", "etf=90", "5"], self.menu.imbalance)
        self.assertIn("The targets must add up to 100.", output)

    def test_a3_a_balance_that_is_shown(self):
        """D2 false."""
        _, output = run_with(
            ["Growth", "etf=50, bond=30, cash=20", "5"], self.menu.imbalance)
        self.assertIn("Growth balance against targets (GBP, allowed gap "
                      "5 points)", output)

    def test_b1_out_of_balance_rows(self):
        """D3 true and false; D4 false; D5 true; D6 true and false; D7
        false."""
        lines = imbalance_lines(
            "Growth", self.report({"etf": 30, "bond": 50, "cash": 20}))
        rows = [line for line in lines
                if line.startswith("  ") and "Type" not in line]
        self.assertEqual(3, len(rows))
        self.assertEqual(
            "Out of balance: bond (under), etf (over)", lines[-2])

    def test_b2_a_type_with_no_target(self):
        """D4 true."""
        lines = imbalance_lines(
            "Growth", self.report({"etf": 60, "bond": 40}))
        self.assertTrue(any("(no target)" in line for line in lines))

    def test_b3_in_balance(self):
        """D5 false."""
        lines = imbalance_lines(
            "Growth", self.report({"etf": 50, "bond": 30, "cash": 20}))
        self.assertIn("In balance: every type is within the allowed gap.",
                      lines)

    def test_b4_holdings_with_no_price(self):
        """D7 true."""
        del self.portfolio.prices["GILT"]
        lines = imbalance_lines(
            "Growth", self.report({"etf": 50, "bond": 30, "cash": 20}))
        self.assertEqual("No price set, so valued at cost: GILT", lines[-1])


if __name__ == "__main__":
    unittest.main()
