"""Rebalancing menu black-box tests: equivalence partitioning.

Tool: unittest. The input of option 15 of the portfolio menu (Suggest
trades to rebalance, PIERCY-09) is split into classes that the menu
treats in the same way, and a value of each class is tried through the
menu, with the typed answers replaced by a list.

  portfolio     none created | a name that is not there | a name (any case)
  targets text  blank | a piece with no number | a type twice | an unknown
                type | a value out of range | a total that is not 100
  gap           not a number (asked again) | below 0 | above 50 | from 0
                to 50
  smallest      not a number (asked again) | below 0 | 0 | a trade size
  holdings      none | worth nothing | in one type | in several types
  result        sells and buys | sells only | buys only | no trade (on
                target, or every trade too small) | holdings with no price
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
    """Run a function with typed answers. Return its output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            function(*arguments)
    return output.getvalue()


class TestRebalancingMenu(unittest.TestCase):
    """Classes of input for option 15."""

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
        """Run option 15 with the typed answers."""
        return run_with(list(answers), self.menu.rebalance)

    def test_the_option_is_in_the_portfolio_menu(self):
        output = run_with(["0"], self.menu.open)
        self.assertIn("15. Suggest trades to rebalance", output)

    def test_the_option_can_be_chosen_from_the_menu(self):
        self.fill()
        output = run_with(["15", "Growth", "etf=40,bond=30,cash=30", "0",
                           "0", "0"], self.menu.open)
        self.assertIn("Growth suggested trades", output)

    def test_no_portfolio_has_been_created(self):
        self.menu.portfolios.clear()
        with patch("builtins.input", side_effect=["Growth"]):
            with self.assertRaises(ValueError) as caught:
                self.menu.rebalance()
        self.assertEqual("Create a portfolio first.", str(caught.exception))

    def test_a_name_that_is_not_there(self):
        with patch("builtins.input", side_effect=["Nothing"]):
            with redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError) as caught:
                    self.menu.rebalance()
        self.assertIn("There is no portfolio called 'Nothing'",
                      str(caught.exception))

    def test_the_name_can_be_in_any_case(self):
        self.fill()
        output = self.ask("  growth ", "etf=100", "0", "0")
        self.assertIn("Growth suggested trades", output)

    def test_targets_text_that_cannot_be_read(self):
        self.fill()
        for text in ("", "  ", "etf", "etf=", "=50", "etf 100"):
            with self.subTest(text=text):
                output = self.ask("Growth", text)
                self.assertIn("Write the targets like this: stock=60, "
                              "bond=30, cash=10", output)
                self.assertNotIn("suggested trades", output)

    def test_a_type_written_twice(self):
        self.fill()
        output = self.ask("Growth", "etf=50, ETF=50")
        self.assertIn("Each asset type can have only one target.", output)

    def test_a_type_that_is_not_an_asset_type(self):
        self.fill()
        output = self.ask("Growth", "gold=100", "0", "0")
        self.assertIn("A target must be for one of these types: "
                      "stock, etf, fund, bond, cash, crypto.", output)

    def test_a_value_out_of_range(self):
        self.fill()
        output = self.ask("Growth", "etf=101", "0", "0")
        self.assertIn("Each target must be a number from 0 to 100.", output)

    def test_a_total_that_is_not_100(self):
        self.fill()
        output = self.ask("Growth", "etf=50, bond=30", "0", "0")
        self.assertIn("The targets must add up to 100.", output)

    def test_a_gap_that_is_not_a_number_is_asked_again(self):
        self.fill()
        output = self.ask("Growth", "etf=100", "many", "0", "0")
        self.assertIn("Please enter a number, such as 5.", output)
        self.assertIn("suggested trades", output)

    def test_a_gap_below_0_or_above_50(self):
        self.fill()
        for gap in ("-1", "50.5", "51"):
            with self.subTest(gap=gap):
                output = self.ask("Growth", "etf=100", gap, "0")
                self.assertIn("The allowed gap must be a number from 0 "
                              "to 50.", output)

    def test_a_smallest_trade_that_is_not_a_number_is_asked_again(self):
        self.fill()
        output = self.ask("Growth", "etf=100", "0", "lots", "0")
        self.assertIn("Please enter a number, such as 5.", output)
        self.assertIn("suggested trades", output)

    def test_a_smallest_trade_below_0(self):
        self.fill()
        output = self.ask("Growth", "etf=100", "0", "-1")
        self.assertIn("The smallest trade must be a number from 0 up.",
                      output)
        self.assertNotIn("suggested trades", output)

    def test_the_prompt_names_the_currency(self):
        self.fill()
        self.portfolio.base_currency = "USD"
        with patch("builtins.input",
                   side_effect=["Growth", "etf=100", "0", "0"]) as typed:
            with redirect_stdout(io.StringIO()):
                self.menu.rebalance()
        self.assertIn("in USD", typed.call_args_list[-1].args[0])

    def test_a_portfolio_with_no_holdings(self):
        output = self.ask("Growth", "etf=100", "0", "0")
        self.assertIn("This portfolio has no holdings yet.", output)

    def test_a_portfolio_worth_nothing(self):
        self.portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 0, 10.0)
        output = self.ask("Growth", "etf=100", "0", "0")
        self.assertIn("worth nothing, so there is no split to show.",
                      output)

    def test_holdings_in_one_type_need_no_trade(self):
        self.portfolio.holdings["VUSA"] = Holding("VUSA", "etf", 5, 10.0)
        output = self.ask("Growth", "etf=100", "0", "0")
        self.assertIn("No trades to suggest.", output)
        self.assertNotIn("Action", output)

    def test_sells_and_buys(self):
        self.fill()
        output = self.ask("Growth", "etf=40,bond=30,cash=30", "0", "0")
        self.assertIn("Growth suggested trades (GBP, total value "
                      "1,000.00)", output)
        self.assertIn("  Sell   etf             100.00       500.00"
                      "       400.00", output)
        self.assertIn("  Buy    cash            100.00       200.00"
                      "       300.00", output)
        self.assertIn("Sell in total 100.00, buy in total 100.00", output)
        self.assertNotIn("more cash", output)
        self.assertNotIn("left over", output)

    def test_sells_only(self):
        self.fill()
        output = self.ask("Growth", "etf=54,bond=33,cash=13", "5", "0")
        self.assertIn("  Sell   cash             70.00       200.00"
                      "       130.00", output)
        self.assertIn("Sell in total 70.00, buy in total 0.00", output)
        self.assertIn("70.00 is left over after these trades.", output)

    def test_buys_only(self):
        self.fill()
        output = self.ask("Growth", "etf=55,bond=28,cash=17", "3", "0")
        self.assertIn("  Buy    etf              50.00       500.00"
                      "       550.00", output)
        self.assertIn("You need 50.00 more cash than these sales bring "
                      "in.", output)

    def test_no_trade_when_every_type_is_on_target(self):
        self.fill()
        output = self.ask("Growth", "etf=50,bond=30,cash=20", "0", "0")
        self.assertIn("No trades to suggest.", output)
        self.assertNotIn("Sell in total", output)

    def test_no_trade_when_every_trade_is_too_small(self):
        self.fill()
        output = self.ask("Growth", "etf=53,bond=27,cash=20", "0", "50")
        self.assertIn("No trades to suggest.", output)

    def test_holdings_with_no_price_are_named(self):
        self.fill()
        output = self.ask("Growth", "etf=50,bond=30,cash=20", "0", "0")
        self.assertIn("No price set, so valued at cost: GILT", output)

    def test_holdings_that_all_have_a_price_name_none(self):
        self.fill()
        self.portfolio.prices["GILT"] = 10.0
        output = self.ask("Growth", "etf=40,bond=30,cash=30", "0", "0")
        self.assertNotIn("No price set", output)

    def test_the_last_line_says_nothing_was_changed(self):
        self.fill()
        output = self.ask("Growth", "etf=40,bond=30,cash=30", "0", "0")
        self.assertTrue(output.rstrip().endswith(
            "These are suggestions only. Nothing has been changed."))

    def test_the_portfolio_is_not_changed(self):
        self.fill()
        before = (dict(self.portfolio.holdings), dict(self.portfolio.prices),
                  list(self.portfolio.transactions))
        self.ask("Growth", "etf=40,bond=30,cash=30", "0", "0")
        self.assertEqual(before, (self.portfolio.holdings,
                                  self.portfolio.prices,
                                  self.portfolio.transactions))

    def test_the_lines_come_from_the_report(self):
        self.fill()
        code, report = suggest_rebalancing(
            self.portfolio, {"etf": 40, "bond": 30, "cash": 30})
        self.assertEqual(OK, code)
        lines = rebalancing_lines("Growth", report)
        self.assertEqual("Growth suggested trades (GBP, total value "
                         "1,000.00)", lines[0])
        self.assertEqual(7, len(lines))


if __name__ == "__main__":
    unittest.main()
