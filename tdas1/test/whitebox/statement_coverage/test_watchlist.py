"""Statement coverage. Tool: unittest.

Execute every update and distinguish all watchlist error statements.
"""

import unittest

from investment_assistant.products import watchlist


class TestWatchlistStatements(unittest.TestCase):
    def test_saved_product_lifecycle(self):
        data = {"A": {}, "B": {}}
        previous = ["A"]
        followed = watchlist(data, previous, "add", "B")
        self.assertEqual(followed, ["A", "B"])
        # Importing a duplicate and saving it again leaves one copy.
        imported = followed + ["B"]
        self.assertEqual(watchlist(data, imported, "add", "B"), followed)
        remaining = watchlist(data, followed, "remove", "A")
        self.assertEqual(remaining, ["B"])
        self.assertEqual(watchlist(data, remaining, "clear"), [])
        self.assertEqual(previous, ["A"])

    def test_validation_messages(self):
        with self.assertRaisesRegex(TypeError, "Expected a list or tuple"):
            watchlist({}, set())
        cases = [
            (([], "rename"), "Invalid action"),
            (([], "view", "unused"), "Unexpected code"),
            (([], "remove", ""), "Product code required"),
            ((["A", 9],), "Invalid saved code"),
            ((["A"], "add", "B"), "Unknown product"),
        ]
        for args, message in cases:
            with self.subTest(args=args):
                with self.assertRaisesRegex(ValueError, message):
                    watchlist({}, *args)
