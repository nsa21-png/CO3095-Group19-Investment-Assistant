"""Tests for issue #20."""

import unittest

from investment_assistant.products import watchlist as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_branch(self):
        args = ([], "view", "F")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ([], "add")
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = (("F", "F"),)
        self.assertEqual(run(DATA, *args), ["F"])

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

    def test_ownership(self):
        saved = ["F"]
        result = run(DATA, saved, "add", "S")
        self.assertEqual(result, ["F", "S"])
        self.assertEqual(saved, ["F"])
        self.assertEqual(run(DATA, ["X"], "remove", "X"), [])
