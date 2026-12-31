"""Portfolio menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked. The menu is PIERCY-01 to PIERCY-03 reached from main.py.

Class  Input             Range                     Value        Expected
EP1    menu choice       on the list (valid)       1 to 5       action runs
EP2    menu choice       0 (valid)                 0            menu closes
EP3    menu choice       off the list (invalid)    99           message
EP4    create details    accepted (valid)          see test     created
EP5    create details    refused (invalid)         blank name   message
EP6    add, portfolios   none yet (invalid)        none         message
EP7    add, portfolio    name not found (invalid)  Nope         message
EP8    add, currency     same as portfolio (valid) Enter        added
EP9    add, currency     other, with rate (valid)  USD, 0.8     added
EP10   add, currency     other, no rate (invalid)  USD, 0       message
EP11   add, details      refused (invalid)         symbol !!    message
EP12   view              none, empty, filled       see tests    text shown
EP13   save              none, valid, refused      see tests    text shown
EP14   load              valid, refused, replaces  see tests    text shown
EP15   result code       known, unknown, in file   see tests    plain words
EP16   main menu         option 6 (valid)          6            opens it
"""

import io
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from investment_assistant import portfolio_menu
from investment_assistant.portfolio import (
    OK, create_portfolio, portfolio_to_dict)
from investment_assistant.portfolio_menu import PortfolioMenu, describe


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class PortfolioMenuClasses(unittest.TestCase):
    """At least one test for each equivalence class."""

    def setUp(self):
        self.menu = PortfolioMenu()
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        before = os.getcwd()
        os.chdir(self.folder)
        self.addCleanup(os.chdir, before)

    def make(self, name="Growth", account_type="ISA", currency="GBP"):
        """Put a portfolio straight into the menu."""
        code, portfolio = create_portfolio(
            self.menu.portfolios, name, account_type, currency, 30)
        self.assertEqual(OK, code)
        return portfolio

    def test_choice_on_the_list(self):
        """EP1: expected the create question to be asked."""
        _, output = run_with(
            ["1", "Growth", "ISA", "GBP", "30", "0"], self.menu.open)
        self.assertIn("Create a portfolio", output)
        self.assertEqual(["Growth"], list(self.menu.portfolios))

    def test_choice_zero_closes(self):
        """EP2: expected the menu to close with no portfolios made."""
        _, output = run_with(["0"], self.menu.open)
        self.assertEqual({}, self.menu.portfolios)
        self.assertIn("Portfolios", output)

    def test_choice_off_the_list(self):
        """EP3: expected the message, then the menu closes."""
        _, output = run_with(["99", "0"], self.menu.open)
        self.assertEqual(1, output.count("That option is not on the list."))

    def test_create_accepted(self):
        """EP4: expected the name trimmed and the type in capitals."""
        _, output = run_with(
            ["1", "  Growth  ", "isa", "gbp", "30", "0"], self.menu.open)
        self.assertIn("Created ISA portfolio Growth in GBP.", output)
        self.assertEqual("Growth", self.menu.portfolios["Growth"].name)

    def test_create_refused(self):
        """EP5: expected the blank name message and no portfolio."""
        _, output = run_with(
            ["1", "   ", "ISA", "GBP", "30", "0"], self.menu.open)
        self.assertIn("The name cannot be blank.", output)
        self.assertEqual({}, self.menu.portfolios)

    def test_add_with_no_portfolio(self):
        """EP6: expected the message to create a portfolio first."""
        _, output = run_with(["2", "0"], self.menu.open)
        self.assertIn("Create a portfolio first.", output)

    def test_add_to_unknown_portfolio(self):
        """EP7: expected the message naming the portfolio."""
        self.make()
        _, output = run_with(["2", "Nope", "0"], self.menu.open)
        self.assertIn("There is no portfolio called 'Nope'.", output)

    def test_add_in_portfolio_currency(self):
        """EP8: expected the holding added without a rate question."""
        portfolio = self.make()
        _, output = run_with(
            ["2", "growth", "vusa", "ETF", "10", "75.5", "", "0"],
            self.menu.open)
        self.assertIn("Added to Growth:", output)
        self.assertIn("VUSA  etf  10 units at average cost 75.50", output)
        self.assertEqual(10, portfolio.holdings["VUSA"].quantity)

    def test_add_merges_a_second_purchase(self):
        """EP8: expected 20 units at the average of 75.50 and 80.00."""
        self.make()
        run_with(["2", "Growth", "VUSA", "etf", "10", "75.5", "", "0"],
                 self.menu.open)
        _, output = run_with(
            ["2", "Growth", "VUSA", "etf", "10", "80", "", "0"],
            self.menu.open)
        self.assertIn("VUSA  etf  20 units at average cost 77.75", output)

    def test_add_in_other_currency_with_rate(self):
        """EP9: expected the cost 100 x 0.8 = 80.00 in GBP."""
        self.make()
        _, output = run_with(
            ["2", "Growth", "AAPL", "stock", "2", "100", "usd", "0.8", "0"],
            self.menu.open)
        self.assertNotIn("Please enter a number", output)
        self.assertIn("AAPL  stock  2 units at average cost 80.00", output)

    def test_add_in_other_currency_without_rate(self):
        """EP10: expected the exchange rate message."""
        self.make()
        _, output = run_with(
            ["2", "Growth", "AAPL", "stock", "2", "100", "usd", "0", "0"],
            self.menu.open)
        self.assertIn("Give an exchange rate above zero", output)
        self.assertEqual({}, self.menu.portfolios["Growth"].holdings)

    def test_add_refused(self):
        """EP11: expected the symbol message and no holding."""
        self.make()
        _, output = run_with(
            ["2", "Growth", "!!", "etf", "10", "75.5", "", "0"],
            self.menu.open)
        self.assertIn("The symbol can have 1 to 12", output)
        self.assertEqual({}, self.menu.portfolios["Growth"].holdings)

    def test_add_asks_again_for_a_bad_number(self):
        """EP11: expected the number question to repeat once."""
        self.make()
        _, output = run_with(
            ["2", "Growth", "VUSA", "etf", "ten", "10", "75.5", "", "0"],
            self.menu.open)
        self.assertEqual(1, output.count("Please enter a number"))
        self.assertIn("Added to Growth:", output)

    def test_view_with_no_portfolios(self):
        """EP12: expected the no portfolios message."""
        _, output = run_with(["3", "0"], self.menu.open)
        self.assertIn("You have no portfolios yet.", output)

    def test_view_with_an_empty_portfolio(self):
        """EP12: expected the portfolio heading and no holdings."""
        self.make()
        _, output = run_with(["3", "0"], self.menu.open)
        self.assertIn("Growth (ISA, GBP)", output)
        self.assertIn("No holdings yet.", output)

    def test_view_with_holdings(self):
        """EP12: expected both holdings listed under the heading."""
        self.make()
        run_with(["2", "Growth", "VUSA", "etf", "10", "75.5", "", "0"],
                 self.menu.open)
        run_with(["2", "Growth", "VGOV", "bond", "5", "98", "", "0"],
                 self.menu.open)
        _, output = run_with(["3", "0"], self.menu.open)
        self.assertIn("VUSA  etf  10 units at average cost 75.50", output)
        self.assertIn("VGOV  bond  5 units at average cost 98.00", output)
        self.assertNotIn("No holdings yet.", output)

    def test_save_with_nothing_to_save(self):
        """EP13: expected the message and no file."""
        _, output = run_with(["4", "0"], self.menu.open)
        self.assertIn("You have no portfolios to save.", output)
        self.assertFalse(os.path.exists("portfolios.json"))

    def test_save_to_the_default_file(self):
        """EP13: expected portfolios.json with the one portfolio."""
        self.make()
        _, output = run_with(["4", "", "0"], self.menu.open)
        self.assertIn("Saved 1 portfolio(s) to portfolios.json.", output)
        with open("portfolios.json", encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual("Growth", data["portfolios"][0]["name"])

    def test_save_refused(self):
        """EP13: expected the missing folder message."""
        self.make()
        path = os.path.join(self.folder, "nofolder", "x.json")
        _, output = run_with(["4", path, "0"], self.menu.open)
        self.assertIn("The folder for that file does not exist.", output)

    def test_load_a_saved_file(self):
        """EP14: expected the saved portfolio and holding back."""
        self.make()
        run_with(["2", "Growth", "VUSA", "etf", "10", "75.5", "", "0"],
                 self.menu.open)
        path = os.path.join(self.folder, "mine.json")
        run_with(["4", path, "0"], self.menu.open)
        fresh = PortfolioMenu()
        _, output = run_with(["5", path, "0"], fresh.open)
        self.assertIn("Loaded 1 portfolio(s) from", output)
        self.assertEqual(
            10, fresh.portfolios["Growth"].holdings["VUSA"].quantity)

    def test_load_a_missing_file(self):
        """EP14: expected the does not exist message."""
        _, output = run_with(["5", "", "0"], self.menu.open)
        self.assertIn("That file does not exist.", output)

    def test_load_a_damaged_file(self):
        """EP14: expected the not valid JSON message."""
        with open("bad.json", "w", encoding="utf-8") as handle:
            handle.write("{not json")
        _, output = run_with(["5", "bad.json", "0"], self.menu.open)
        self.assertIn("That file is not valid JSON.", output)

    def test_load_replaces_after_yes(self):
        """EP14: expected the old portfolio to be replaced."""
        self.make("Old")
        other = PortfolioMenu()
        create_portfolio(other.portfolios, "New", "GIA", "USD", 40)
        run_with(["4", "other.json", "0"], other.open)
        _, output = run_with(["5", "other.json", "y", "0"], self.menu.open)
        self.assertIn("Loaded 1 portfolio(s) from other.json.", output)
        self.assertEqual(["New"], list(self.menu.portfolios))

    def test_load_keeps_the_old_after_no(self):
        """EP14: expected nothing loaded and the old portfolio kept."""
        self.make("Old")
        _, output = run_with(["5", "other.json", "n", "0"], self.menu.open)
        self.assertIn("Nothing was loaded.", output)
        self.assertEqual(["Old"], list(self.menu.portfolios))

    def test_describe_known_unknown_and_in_a_file(self):
        """EP15: expected plain words for each kind of code."""
        self.assertEqual("The name cannot be blank.", describe("NAME_EMPTY"))
        self.assertEqual(
            "Something went wrong (ZZZ).", describe("ZZZ"))
        self.assertEqual(
            "The name cannot be blank. This is portfolio 3 in the file.",
            describe("NAME_EMPTY:2"))

    def test_a_damaged_entry_names_its_position(self):
        """EP15: expected the position of the damaged portfolio."""
        entry = portfolio_to_dict(self.make())
        entry["account_type"] = "XYZ"
        with open("bad.json", "w", encoding="utf-8") as handle:
            json.dump({"version": 1, "portfolios": [entry]}, handle)
        _, output = run_with(["5", "bad.json", "0"], PortfolioMenu().open)
        self.assertIn("This is portfolio 1 in the file.", output)

    def test_main_menu_opens_it(self):
        """EP16: expected the portfolio menu from main.py option 6."""
        with patch.object(portfolio_menu, "PORTFOLIO_MENU", PortfolioMenu()):
            _, output = run_with(["6", "0", "0"], main.main)
        self.assertIn("6. Portfolios", output)
        self.assertIn("1. Create a portfolio", output)


if __name__ == "__main__":
    unittest.main()
