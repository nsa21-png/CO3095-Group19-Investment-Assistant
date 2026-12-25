"""Replay the bounded tree with independently derived expected results."""

import unittest

from investment_assistant.products import watchlist as run
from tdas1.path_checks import check_tree

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):
    def test_all_paths(self):
        check_tree(self, run, 41, concolic=True)

    def test_concolic(self):
        args = (["F"], "add", "F")
        self.assertEqual(run(DATA, *args), ["F"])
        args = (["F"], "add", "S")
        self.assertEqual(run(DATA, *args), ["F", "S"])
