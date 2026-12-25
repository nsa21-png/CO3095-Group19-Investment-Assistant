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
