"""Performance menu white-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Functions under
test: PortfolioMenu.performance, performance_lines and percent_text
(PIERCY-06). Every decision is made true and false at least once.

Decision                                          True    False
D1  the portfolio cannot be valued                A1      A2
D2  the number is None (percent_text)             A5      A2
D3  (loop) there is another row                   A2      A2
D4  the row is not priced                         A3      A2
D5  there is a best row                           A2      A4
D6  there are holdings with no price              A3      A2
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant.portfolio import (
    Holding, OK, create_portfolio, portfolio_performance)
from investment_assistant.portfolio_menu import (
    PortfolioMenu, percent_text, performance_lines)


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
            self.menu.portfolios, "Growth", "ISA", "GBP", 30)
        self.assertEqual(OK, code)

    def test_a1_portfolio_that_cannot_be_valued(self):
        """D1 true."""
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("no holdings yet", output)

    def test_a2_every_row_is_priced(self):
        """D1 false; D3 true and false; D4 false; D5 true; D6 false."""
        self.portfolio.holdings["A"] = Holding("A", "stock", 1, 10.0)
        self.portfolio.holdings["B"] = Holding("B", "stock", 1, 10.0)
        self.portfolio.prices.update({"A": 12.0, "B": 9.0})
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("Best: A. Worst: B.", output)
        self.assertEqual(2, sum(
            line.startswith("  A") or line.startswith("  B")
            for line in output.splitlines()))

    def test_a3_a_row_that_is_not_priced(self):
        """D4 true; D6 true."""
        self.portfolio.holdings["A"] = Holding("A", "stock", 1, 10.0)
        _, output = run_with(["Growth"], self.menu.performance)
        self.assertIn("A*", output)
        self.assertIn("valued at cost: A", output)

    def test_a4_no_best_row(self):
        """D5 false."""
        self.portfolio.holdings["CASH"] = Holding("CASH", "cash", 5, 1.0)
        _, report = portfolio_performance(self.portfolio)
        lines = performance_lines("Growth", report)
        self.assertFalse(any(line.startswith("Best") for line in lines))

    def test_a5_percent_of_none(self):
        """D2 true and false."""
        self.assertEqual("n/a", percent_text(None))
        self.assertEqual("0.00%", percent_text(0))


if __name__ == "__main__":
    unittest.main()
