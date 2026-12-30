"""Condition testing. Tool: unittest.

Test the operands of both validation ORs and the removal AND.
"""

import unittest

from investment_assistant.products import watchlist


class TestWatchlistConditions(unittest.TestCase):
    def test_non_text_or_blank_short_circuit(self):
        # True/skip, False/True, False/False. None has no strip method.
        for value in (None, "   "):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "Product code"):
                    watchlist({}, [], "remove", value)
                with self.assertRaisesRegex(ValueError, "Invalid saved"):
                    watchlist({}, [value])
        self.assertEqual(watchlist({}, ["X"], "remove", "X"), [])

    def test_remove_and_equal(self):
        catalogue = {"A": {}, "B": {}}
        for action, code, output in [
                ("add", "A", ["A"]),       # False / skipped
                ("remove", "B", ["A"]),    # True / False
                ("remove", "A", [])]:      # True / True
            with self.subTest(action=action, code=code):
                self.assertEqual(watchlist(catalogue, ["A"], action, code),
                                 output)
