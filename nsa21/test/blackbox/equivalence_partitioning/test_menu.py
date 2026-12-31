"""Text menu black-box tests: equivalence partitioning.

Tool: unittest. The typed answers are supplied by the test, and the printed
text is checked.

Class  Input          Range                       Value     Expected
EP1    menu choice    on the list (valid)         1         option runs
EP2    menu choice    0 (valid)                   0         menu closes
EP3    menu choice    off the list (invalid)      7, -1     message
EP4    typed number   a number (valid)            5         accepted
EP5    typed number   not a number (invalid)      abc       asked again
EP6    typed number   not finite (invalid)        nan, inf  asked again
EP7    calculator     values allowed (valid)      see test  result shown
EP8    calculator     value refused (invalid)     -5        message
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from investment_assistant import menu


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class TestMenu(unittest.TestCase):
    """At least one test for each equivalence class."""

    def test_numbers(self):
        """EP4 to EP6: expected 5 after the invalid answers."""
        result, output = run_with(
            ["abc", "nan", "inf", "5"], menu.read_number, "Number: ")
        self.assertEqual(5, result)
        self.assertEqual(3, output.count("Please enter a number"))

    def test_choice_off_the_list(self):
        """EP2 and EP3: expected two messages, then the menu closes."""
        _, output = run_with(["7", "-1", "0"], main.main)
        self.assertEqual(2, output.count("That option is not on the list."))

    def test_growth(self):
        """EP1 and EP7: expected £17,065.21."""
        _, output = run_with(
            ["1", "1", "1000", "100", "5", "10", "n", "0", "0"], main.main)
        self.assertIn("Final value: £17,065.21", output)

    def test_fee_impact(self):
        """EP1 and EP7: expected a saving of £929.40."""
        _, output = run_with(
            ["1", "2", "1000", "100", "5", "10", "1.5", "0.5", "0", "0"],
            main.main)
        self.assertIn("The cheaper fee is the other, by £929.40.", output)

    def test_returns(self):
        """EP1 and EP7: expected 6.8% a year after inflation."""
        _, output = run_with(
            ["1", "3", "1000", "2", "1100", "1210", "3", "0", "0"], main.main)
        self.assertIn("6.8% (ahead of inflation)", output)

    def test_platform_costs(self):
        """EP1 and EP7: expected Beta at £63.00, saving £57.00."""
        _, output = run_with(
            ["1", "4", "20000", "12", "2", "Beta", "0.45", "0", "1.5", "45",
             "", "0", "120", "0", "0", "0", "0"], main.main)
        self.assertIn("Beta: £63.00\nPlatform 2: £120.00", output)
        self.assertIn("Choosing Beta saves up to £57.00 a year.", output)

    def test_capital_gains_tax(self):
        """EP1 and EP7: expected £10,842.00, as in GOV.UK's example."""
        _, output = run_with(
            ["1", "5", "1", "60000", "7400", "20000", "0", "0"], main.main)
        self.assertIn("Taxed at 18%: £17,700.00", output)
        self.assertIn("Estimated tax: £10,842.00", output)

    def test_dividend_tax(self):
        """EP1 and EP7: expected £268.75, as in GOV.UK's example."""
        _, output = run_with(
            ["1", "6", "2", "1000", "2000", "29570", "0", "0"], main.main)
        self.assertIn("Taxed at 10.75%: £2,500.00", output)
        self.assertIn("Estimated tax: £268.75", output)

    def test_retirement_income(self):
        """EP1 and EP7: expected 22000 a year from 67 to 76, then short."""
        _, output = run_with(
            ["1", "7", "66", "67", "100000", "0", "0", "22000", "12000", "0",
             "0"], main.main)
        self.assertIn("Savings at 67: £100,000.00", output)
        self.assertIn("falls below £22,000.00 at age 77.", output)
        self.assertIn("lowest yearly income would be £12,000.00.", output)

    def test_debt_or_invest(self):
        """EP1 and EP7: expected £874.05 better to pay off the debt."""
        _, output = run_with(
            ["1", "8", "5000", "20", "150", "100", "5", "5", "0", "0"],
            main.main)
        self.assertIn("Pay off debt first: £9,654.85 "
                      "(debt cleared in month 25)", output)
        self.assertIn("Better option: pay off debt, by £874.05.", output)

    def test_lump_sum_or_drip_feed(self):
        """EP1 and EP7: expected £2,500.00 better to drip-feed."""
        _, output = run_with(
            ["1", "9", "12000", "12", "0", "0", "50", "7", "0", "0"],
            main.main)
        self.assertIn("Lump sum: £6,000.00", output)
        self.assertIn("Ahead: drip-feeding, by £2,500.00.", output)

    def test_refused_value(self):
        """EP8: expected a message, then the menu again."""
        _, output = run_with(
            ["1", "1", "-5", "0", "5", "1", "n", "0", "0"], main.main)
        self.assertIn("Lump sum cannot be negative.", output)


if __name__ == "__main__":
    unittest.main()
