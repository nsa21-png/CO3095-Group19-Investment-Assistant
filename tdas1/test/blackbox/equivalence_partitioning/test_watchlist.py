"""Tests for issue #20."""

import unittest

from investment_assistant.products import watchlist as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_equivalence(self):
        args = ([], "add", "S")
        self.assertEqual(run(DATA, *args), ["S"])
        args = ([], "add", "X")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ([], "edit")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ("F",)
        with self.assertRaises(TypeError):
            run(DATA, *args)

    def test_invalid_requests(self):
        with self.assertRaises(TypeError):
            run(DATA, None)
        for args in [([], "bad"), ([], "clear", "F"), ([], "add", "X"),
                     ([], "remove", None), ([], "add", " "), ([1],),
                     ([" "],)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                run(DATA, *args)

    def test_actions(self):
        self.assertEqual(run(DATA, ["S"], "clear"), [])
        self.assertEqual(run(DATA, [], "add", "F"), ["F"])
        self.assertEqual(run(DATA, ["F"], "add", "F"), ["F"])
        self.assertEqual(run(DATA, ["F", "S"], "remove", "F"), ["S"])
        self.assertEqual(run(DATA, ["S", "S"]), ["S"])
