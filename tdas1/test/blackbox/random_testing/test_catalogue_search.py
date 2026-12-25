"""Tests for issue #19."""

import unittest
from random import Random

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_random(self):
        rng = Random(19)
        for _ in range(100):
            low, high = sorted(rng.sample(range(120), 2))
            expected = [k for k, v in DATA.items()
                        if v["price"] in range(low, high + 1)]
            self.assertEqual(list(run(DATA, "", None, low, high)), expected)

    def test_random_bad_filters(self):
        rng = Random(190)
        for _ in range(40):
            bad = rng.choice([False, -rng.randint(1, 100), 0.005])
            with self.assertRaises(ValueError):
                run(DATA, minimum=bad)
            with self.assertRaises(ValueError):
                run(DATA, maximum=bad)
            with self.assertRaises(ValueError):
                run(DATA, kind="invalid" + str(rng.random()))
            with self.assertRaises(TypeError):
                run(DATA, query=rng.randint(1, 20))
            with self.assertRaises(ValueError):
                run({"X": {"name": "A", "price": bad}})
            self.assertEqual(run(DATA, "absent", "bond"), {})
