"""Replay the bounded tree with independently derived expected results."""

import unittest

from investment_assistant.products import catalogue_search as run
from tdas1.path_checks import check_tree

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):
    def test_all_paths(self):
        check_tree(self, run, 267, concolic=True)

    def test_concolic(self):
        args = ("", None, 0, 99)
        self.assertEqual("".join(run(DATA, *args)), "FB")
        args = ("", None, 0, 100)
        self.assertEqual("".join(run(DATA, *args)), "FSB")

    def test_pound_partitions(self):
        # Independent paths through _pounds, including non-finite amounts.
        from decimal import Decimal

        from investment_assistant.products import _pounds

        cases = [
            (False, None), (float("inf"), None), (-1, None),
            (0, Decimal(0)), (Decimal("9.990"), Decimal("9.99")),
            (9.991, None), (9.99, Decimal("9.99")),
        ]
        for value, expected in cases:
            with self.subTest(amount=value):
                self.assertEqual(_pounds(value), expected)
