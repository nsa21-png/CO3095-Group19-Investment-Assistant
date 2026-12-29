"""Integration testing. Tool: unittest.

Drive the product screens through the real main menu.
"""

import io
import runpy
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main


def session(*answers):
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers) as keyboard:
        with redirect_stdout(output):
            main.main()
    if keyboard.call_count != len(answers):
        raise AssertionError("Menu exited before consuming all choices")
    return output.getvalue()


class TestProductMenu(unittest.TestCase):
    def test_program_entry_point(self):
        output = io.StringIO()
        with patch("builtins.input", return_value="0") as keyboard:
            with redirect_stdout(output):
                runpy.run_path(main.__file__, run_name="__main__")
        keyboard.assert_called_once()
        lines = output.getvalue().splitlines()
        self.assertEqual(lines[2:6], [
            "1. Investment calculators", "2. Catalogue search",
            "3. Watchlist", "4. Price alerts",
        ])

    def test_browse_and_filter(self):
        all_items = session("2", "", "", "", "", "0")
        for name in ("Oak Growth", "River Energy", "City Bond"):
            self.assertIn(name, all_items)
        result = session("2", "oak", "FUND", "£9.99", "9.99", "0")
        self.assertIn("FND  Oak Growth (fund)  £9.99", result)
        self.assertNotIn("River Energy", result)
        self.assertNotIn("City Bond", result)

    def test_search_recovery(self):
        for price in ("9.991", "-1", "nan", "£", "1e5"):
            with self.subTest(text=price):
                text = session("2", "", "", price,
                               "2", "missing", "", "", "", "0")
                self.assertIn("Enter pounds and pence", text)
                self.assertIn("No products match", text)

    def test_saved_choices_survive_submenu_exit(self):
        text = session("3", "2", "shr", "0", "3", "1", "2", "bad",
                       "3", "SHR", "2", "bnd", "4", "0", "0")
        self.assertEqual(text.count("Your watchlist\n"), 3)
        self.assertEqual(text.count("Your watchlist is empty."), 2)
        self.assertIn("Unknown product", text)
        self.assertIn("Your watchlist is empty.", session("3", "1", "0", "0"))

    def test_price_change_is_visible_across_all_screens(self):
        text = session("3", "2", "fnd", "0", "4", "1", "fnd", "Up", "10",
                       "3", "FND", "10.00", "0", "3", "1", "0",
                       "2", "FND", "", "10", "10", "0")
        self.assertIn("(now £9.99) - Waiting", text)
        self.assertIn("(now £10.00) - TRIGGERED", text)
        self.assertEqual(text.count("Oak Growth (fund)  £10.00"), 3)
        self.assertIn("£9.99", session("2", "FND", "", "", "", "0"))

    def test_duplicate_and_removal(self):
        text = session("4", "1", "SHR", "down", "25", "0",
                       "4", "1", "shr", "DOWN", "25.00", "4", "0",
                       "4", "1", "2", "4", "0", "0")
        self.assertIn("already saved", text)
        self.assertIn("Unknown alert number", text)
        self.assertIn("Alert removed", text)
        self.assertEqual(text.count("No alerts saved."), 2)

    def test_bad_rule_or_price_leaves_existing_alert_unchanged(self):
        text = session("4", "1", "BND", "down", "90",
                       "1", "BND", "side", "88", "3", "XXX",
                       "3", "BND", "", "2", "0", "0")
        self.assertEqual(text.count("Please check your answers"), 3)
        self.assertEqual(text.count("£100.00) - Waiting"), 2)
