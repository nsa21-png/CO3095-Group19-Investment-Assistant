"""Balance menu black-box tests: equivalence partitioning.

Tool: unittest. The input of option 14 of the portfolio menu (Check the
balance against targets, PIERCY-08) is split into classes that the menu
treats in the same way, and a value of each class is tried through the
menu, with the typed answers replaced by a list.

  portfolio     none created | a name that is not there | a name (any case)
  targets text  blank | a piece with no number | a type twice | an unknown
                type | a value out of range | a total that is not 100 |
                written with = or : and with or without a percent sign
  gap           not a number (asked again) | below 0 | above 50 | from 0
                to 50
  holdings      none | worth nothing | in one type | in several types
  result        in balance | out of balance (over, under) | a type with no
                target | a target for a type that is not held | holdings
                with no price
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
    """Run a function with typed answers. Return its output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            function(*arguments)
    return output.getvalue()


class TestBalanceMenu(unittest.TestCase):
    """Classes of input for option 14."""

    def setUp(self):
        self.menu = PortfolioMenu()
        code, self.portfolio = create_portfolio(
            self.menu.portfolios, "Growth", "GIA", "GBP", 30)
        self.assertEqual(OK, code)

    def fill(self):
        """Hold 500 in etf, 300 in bond (not priced) and 200 in cash."""
        holdings = self.portfolio.holdings
        holdings["VUSA"] = Holding("VUSA", "etf", 50, 10.0)
        holdings["GILT"] = Holding("GILT", "bond", 30, 10.0)
        holdings["CASH"] = Holding("CASH", "cash", 200, 1.0)
        self.portfolio.prices["VUSA"] = 10.0

    def ask(self, *answers):
        """Run option 14 with the typed answers."""
        return run_with(list(answers), self.menu.imbalance)

    def test_the_option_is_in_the_portfolio_menu(self):
        output = run_with(["0"], self.menu.open)
        self.assertIn("14. Check the balance against targets", output)

    def test_the_option_can_be_chosen_from_the_menu(self):
        self.fill()
        output = run_with(["14", "Growth", "etf=50,bond=30,cash=20", "5",
                           "0"], self.menu.open)
        self.assertIn("balance against targets", output)

    def test_no_portfolio_has_been_created(self):
        self.menu.portfolios.clear()
        with patch("builtins.input", side_effect=["Growth"]):
            with self.assertRaises(ValueError) as caught:
                self.menu.imbalance()
        self.assertEqual("Create a portfolio first.", str(caught.exception))

    def test_a_name_that_is_not_there(self):
        with patch("builtins.input", side_effect=["Nothing"]):
            with redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError) as caught:
                    self.menu.imbalance()
        self.assertIn("There is no portfolio called 'Nothing'",
                      str(caught.exception))

    def test_the_name_can_be_in_any_case(self):
        self.fill()
        output = self.ask("  growth ", "etf=100", "5")
        self.assertIn("Growth balance against targets", output)

    def test_targets_text_that_cannot_be_read(self):
        self.fill()
        for text in ("", "  ", "etf", "etf=", "=50", "etf 100", "etf=1e2"):
            with self.subTest(text=text):
                output = self.ask("Growth", text)
                self.assertIn("Write the targets like this: stock=60, "
                              "bond=30, cash=10", output)

    def test_a_type_written_twice(self):
        self.fill()
        output = self.ask("Growth", "etf=50, ETF=50")
        self.assertIn("Each asset type can have only one target.", output)

    def test_a_type_that_is_not_an_asset_type(self):
        self.fill()
        output = self.ask("Growth", "gold=100", "5")
        self.assertIn("A target must be for one of these types: "
                      "stock, etf, fund, bond, cash, crypto.", output)

    def test_a_value_out_of_range(self):
        self.fill()
        output = self.ask("Growth", "etf=101", "5")
        self.assertIn("Each target must be a number from 0 to 100.", output)

    def test_a_total_that_is_not_100(self):
        self.fill()
        output = self.ask("Growth", "etf=50, bond=30", "5")
        self.assertIn("The targets must add up to 100.", output)

    def test_both_separators_and_the_percent_sign(self):
        self.fill()
        output = self.ask("Growth", "etf: 50%, bond=30 %, cash:20", "5")
        self.assertIn("In balance", output)

    def test_a_gap_that_is_not_a_number_is_asked_again(self):
        self.fill()
        output = self.ask("Growth", "etf=100", "many", "5")
        self.assertIn("Please enter a number, such as 5.", output)
        self.assertIn("balance against targets", output)

    def test_a_gap_below_0_or_above_50(self):
        self.fill()
        for gap in ("-1", "50.5", "51"):
            with self.subTest(gap=gap):
                output = self.ask("Growth", "etf=100", gap)
                self.assertIn("The allowed gap must be a number from 0 "
                              "to 50.", output)

    def test_a_gap_from_0_to_50(self):
        self.fill()
        for gap, shown in (("0", "0"), ("2.5", "2.5"), ("50", "50")):
            with self.subTest(gap=gap):
                output = self.ask("Growth", "etf=50,bond=30,cash=20", gap)
                self.assertIn(f"allowed gap {shown} points", output)

    def test_a_portfolio_with_no_holdings(self):
        output = self.ask("Growth", "etf=100", "5")
        self.assertIn("This portfolio has no holdings yet.", output)

    def test_a_portfolio_worth_nothing(self):
        self.portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 0, 10.0)
        output = self.ask("Growth", "etf=100", "5")
        self.assertIn("worth nothing, so there is no split to show.",
                      output)

    def test_holdings_in_one_type(self):
        self.portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
        output = self.ask("Growth", "etf=100", "5")
        self.assertIn("  etf              50.00  100.00%  100.00%    "
                      "+0.00  ok", output)

    def test_holdings_that_are_in_balance(self):
        self.fill()
        output = self.ask("Growth", "etf=50,bond=30,cash=20", "5")
        self.assertIn("Total value 1,000.00", output)
        self.assertIn("In balance: every type is within the allowed gap.",
                      output)
        self.assertNotIn("Out of balance", output)

    def test_holdings_that_are_out_of_balance(self):
        self.fill()
        output = self.ask("Growth", "etf=30,bond=50,cash=20", "5")
        self.assertIn("Out of balance: bond (under), etf (over)", output)
        self.assertIn("Largest gap: bond (20.00 points)", output)
        self.assertNotIn("In balance", output)

    def test_a_type_with_no_target_and_a_target_for_a_type_not_held(self):
        self.fill()
        output = self.ask("Growth", "etf=60,bond=30,stock=10", "5")
        self.assertIn("cash", output)
        self.assertIn("(no target)", output)
        self.assertIn("stock", output)
        self.assertIn("Out of balance", output)

    def test_holdings_with_no_price_are_named(self):
        self.fill()
        output = self.ask("Growth", "etf=50,bond=30,cash=20", "5")
        self.assertIn("No price set, so valued at cost: GILT", output)

    def test_the_lines_show_a_zero_gap_without_a_minus_sign(self):
        self.portfolio.holdings["A"] = Holding("A", "stock", 1, 1.0)
        self.portfolio.holdings["B"] = Holding("B", "bond", 1, 1.0)
        self.portfolio.holdings["C"] = Holding("C", "etf", 1, 1.0)
        for symbol in "ABC":
            self.portfolio.prices[symbol] = 1.0
        code, report = detect_imbalance(
            self.portfolio, {"stock": 33.333, "bond": 33.333, "etf": 33.334})
        lines = imbalance_lines("Growth", report)
        self.assertFalse(any("-0.00" in line for line in lines))

    def test_the_portfolio_is_not_changed(self):
        self.fill()
        before = (dict(self.portfolio.holdings), dict(self.portfolio.prices))
        self.ask("Growth", "etf=100", "5")
        self.assertEqual(before, (self.portfolio.holdings,
                                  self.portfolio.prices))


if __name__ == "__main__":
    unittest.main()
