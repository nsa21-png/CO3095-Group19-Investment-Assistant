"""Category partition. Tools: TSLgenerator and unittest.

Tests for issue #20.
"""

import unittest

from investment_assistant.products import watchlist as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_category_frames(self):
        # Ordinary frames in TSLgenerator key order.
        frames = [
            (([], 'add', 'F'), ['F']),
            (([], 'add', 'S'), ['S']),
            (([], 'remove', 'F'), []),
            (([], 'remove', 'S'), []),
            ((['F'], 'add', 'F'), ['F']),
            ((['F'], 'add', 'S'), ['F', 'S']),
            ((['F'], 'remove', 'F'), []),
            ((['F'], 'remove', 'S'), ['F']),
        ]
        for args, expected in frames:
            with self.subTest(inputs=args):
                result = run(DATA, *args)
                self.assertEqual(list(result), expected)

    def test_special_frames(self):
        # Invalid action
        args = ([], "x")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Bad saved list
        args = (None,)
        with self.assertRaises(TypeError):
            run(DATA, *args)
        # Unexpected code
        args = ([], "view", "F")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Empty code
        args = ([], "add", " ")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Invalid item
        args = ([1],)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Unknown product
        args = ([], "add", "X")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        # Repeated
        args = (["F", "F"],)
        self.assertEqual(list(run(DATA, *args)), ["F"])
        # Clear saved
        args = (["F"], "clear")
        self.assertEqual(list(run(DATA, *args)), [])
