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
        self.assertIn("not on the list", output_for(["4", "0"]))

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


if __name__ == "__main__":
    unittest.main()
