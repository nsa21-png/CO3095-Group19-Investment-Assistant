"""Tests for issue #20."""

import unittest
from random import Random

from investment_assistant.products import watchlist as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_random(self):
        rng = Random(20)
        saved = []
        model = {}
        for _ in range(100):
            code = rng.choice("FSB")
            if rng.choice([True, False]):
                model[code] = None
                saved = run(DATA, saved, "add", code)
            else:
                model.pop(code, None)
                saved = run(DATA, saved, "remove", code)
            self.assertEqual(saved, list(model))

    def test_random_actions(self):
        rng = Random(200)
        for _ in range(60):
            saved = rng.choices("SFB", k=rng.randrange(10))
            self.assertEqual(run(DATA, saved), list(dict.fromkeys(saved)))
            self.assertEqual(run(DATA, saved, "clear"), [])
            bad = rng.choice([None, 1, "", "  "])
            with self.assertRaises(ValueError):
                run(DATA, saved + [bad])
            with self.assertRaises(ValueError):
                run(DATA, saved, "add", bad)
            with self.assertRaises(ValueError):
                run(DATA, saved, "clear", "S")
            with self.assertRaises(ValueError):
                run(DATA, saved, "add", "X" + str(rng.random()))
            with self.assertRaises(ValueError):
                run(DATA, saved, "edit")
            with self.assertRaises(TypeError):
                run(DATA, rng.random())
