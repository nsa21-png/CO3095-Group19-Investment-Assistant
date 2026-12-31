"""Text menu white-box tests: branch coverage.

Tools: unittest and coverage.py with --branch. Every decision in menu.py and
calculator_menu.py is taken both ways.

Decision                       True test       False test
B1  choice == 0                every test      every test
B2  choice off the list        test_b2         test_b5
B3  number is finite           every test      test_b3
B4  years > 60                 test_b4         test_b6
B5  cheaper option is "same"   test_b5         test_b5
B6  loop over the years        test_b6         loop exit, same test
B7  number of platforms wrong  test_b7         test_b8
B8  outcome is "same cost"     test_b8         test_b8
B9  outcome is "joint"         test_b8         test_b8
B10 number of sales wrong      test_b10        test_b11
B11 no tax to pay              test_b11        test_b11
B12 number of dividends wrong  test_b12        test_b13
B13 a band is taxed            test_b13        loop exit, same test
B14 income is never short      test_b14        test_b14
B15 advice is no difference    test_b15        test_b15
B16 a market fall is tested    test_b16        test_b16
B17 neither option is ahead    test_b17        test_b16
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant import calculator_menu


def output_for(answers):
    """Run the calculator menu with typed answers. Return its output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            calculator_menu.open_menu()
    return output.getvalue()


class TestMenuBranches(unittest.TestCase):
    """Takes every branch in the menu code at least once."""

    def test_b2_true(self):
        """Expected: a message, then the menu closes."""
        self.assertIn("not on the list", output_for(["99", "0"]))

    def test_b3_false(self):
        """Expected: asked again after text and after infinity."""
        output = output_for(
            ["1", "x", "inf", "1000", "0", "5", "1", "y", "0"])
        self.assertEqual(2, output.count("Please enter a number"))
        self.assertIn("Final value: £1,050.00", output)

    def test_b4_true(self):
        """Expected: 61 years is refused before any values are asked for."""
        output = output_for(["3", "1000", "61", "0"])
        self.assertIn("Enter values for 1 to 60 years.", output)

    def test_b5(self):
        """Expected: yours, the other, then the same."""
        cases = [("2", "The cheaper fee is yours"),
                 ("0", "The cheaper fee is the other"),
                 ("1", "Both fees are the same")]
        for other_fee, expected in cases:
            with self.subTest(other_fee=other_fee):
                output = output_for(
                    ["2", "1000", "0", "5", "1", "1", other_fee, "0"])
                self.assertIn(expected, output)

    def test_b6_two_years(self):
        """Expected: a 21% total return."""
        output = output_for(["3", "1000", "2", "1100", "1210", "3", "0"])
        self.assertIn("Total return: 21.0%", output)

    def test_b7_true(self):
        """Expected: 1 and 11 platforms are refused before any names."""
        for number in ("1", "11"):
            with self.subTest(number=number):
                output = output_for(["4", "1000", "0", number, "0"])
                self.assertIn("Compare 2 to 10 platforms.", output)

    def test_b8_and_b9(self):
        """Expected: one cheapest, joint cheapest, then the same."""
        cases = [((10, 20), "Choosing Platform 1 saves up to £10.00"),
                 ((10, 10, 20), "More than one platform has the lowest"),
                 ((10, 10), "Every platform costs the same.")]
        for flat_fees, expected in cases:
            answers = ["4", "1000", "0", str(len(flat_fees))]
            for fee in flat_fees:
                answers += ["", "0", str(fee), "0", "0"]
            with self.subTest(expected=expected):
                self.assertIn(expected, output_for(answers + ["0"]))

    def test_b10_true(self):
        """Expected: 0 and 21 sales are refused before any amounts."""
        for number in ("0", "21"):
            with self.subTest(number=number):
                output = output_for(["5", number, "0"])
                self.assertIn("Enter from 1 to 20 sales.", output)

    def test_b11(self):
        """Expected: a loss, a gain with no tax, then 5000 x 18%."""
        cases = [("500", "Total losses: £500.00\nNo Capital Gains Tax"),
                 ("3000", "Total losses: £0.00\nNo Capital Gains Tax"),
                 ("9000", "Estimated tax: £900.00")]
        for received, expected in cases:
            with self.subTest(received=received):
                output = output_for(["5", "1", received, "1000", "0", "0"])
                self.assertIn(expected, output)

    def test_b12_true(self):
        """Expected: 0 and 51 dividends are refused before any amounts."""
        for number in ("0", "51"):
            with self.subTest(number=number):
                output = output_for(["6", number, "0"])
                self.assertIn("Enter from 1 to 50 dividends.", output)

    def test_b13(self):
        """Expected: no band is shown for 500, and one for 2500."""
        output = output_for(["6", "1", "500", "20000", "0"])
        self.assertNotIn("Taxed at", output)
        output = output_for(["6", "1", "2500", "20000", "0"])
        self.assertIn("Taxed at 10.75%: £2,000.00", output)

    def test_b14(self):
        """Expected: 20000 left at 90, then short from 77."""
        cases = [("250000", "Savings left at 90: £20,000.00"),
                 ("100000", "You are not saving enough.")]
        for savings, expected in cases:
            with self.subTest(savings=savings):
                output = output_for(["7", "66", "67", savings, "0", "0",
                                     "22000", "12000", "0"])
                self.assertIn(expected, output)

    def test_b15(self):
        """Expected: a clear winner, then no difference, still in debt."""
        cases = [("30", "Better option: pay off debt"),
                 ("0", "still in debt)\nBoth options come out about the")]
        for debt_rate, expected in cases:
            with self.subTest(debt_rate=debt_rate):
                output = output_for(["8", "9000", debt_rate, "100", "100",
                                     "0", "1", "0"])
                self.assertIn(expected, output)

    def test_b16(self):
        """Expected: the month is asked for only when there is a fall."""
        cases = [(["10", "1"], "Ahead: drip-feeding"),
                 (["0"], "Ahead: lump sum")]
        for fall, expected in cases:
            with self.subTest(expected=expected):
                output = output_for(
                    ["9", "2000", "2", "10", "0"] + fall + ["0"])
                self.assertIn(expected, output)

    def test_b17(self):
        """Expected: the same, with no growth, interest or fall."""
        output = output_for(["9", "2000", "2", "0", "0", "0", "0"])
        self.assertIn("Both options come out the same.", output)


if __name__ == "__main__":
    unittest.main()
