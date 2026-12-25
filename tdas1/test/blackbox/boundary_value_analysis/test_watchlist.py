"""Tests for issue #20."""

import unittest

from investment_assistant.products import watchlist as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_boundary(self):
        args = ([], "remove", "S")
        self.assertEqual(run(DATA, *args), [])
        args = (["S"], "remove", "S")
        self.assertEqual(run(DATA, *args), [])
        args = (["S"], "add", "S")
        self.assertEqual(run(DATA, *args), ["S"])

    def test_ownership(self):
        saved = ["F"]
        result = run(DATA, saved, "add", "S")
        self.assertEqual(result, ["F", "S"])
        self.assertEqual(saved, ["F"])
        self.assertEqual(run(DATA, ["X"], "remove", "X"), [])

    def test_first_last_and_missing(self):
        for saved in [["S", "F"], ["F", "S"], ["F", "S", "F"]]:
            self.assertEqual(run(DATA, saved, "remove", "F"), ["S"])
            self.assertEqual(run(DATA, saved, "add", "S"), ["S", "F"]
                             if saved[0] == "S" else ["F", "S"])
            self.assertEqual(run(DATA, saved, "clear"), [])
        for args in [([], "view", "F"), ([], "add", " "), ([], "x"),
                     ([], "add", "X"), ([1],), (["F", " "],)]:
            with self.assertRaises(ValueError):
                run(DATA, *args)
        with self.assertRaises(TypeError):
            run(DATA, None)
