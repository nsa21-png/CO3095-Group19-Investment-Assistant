"""Tests for issue #19."""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_equivalence(self):
        args = ("  gRoWth ",)
        self.assertEqual("".join(run(DATA, *args)), "F")
        args = ("absent",)
        self.assertEqual("".join(run(DATA, *args)), "")
        args = (None,)
        with self.assertRaises(TypeError):
            run(DATA, *args)
        args = ("", "cash")
        with self.assertRaises(ValueError):
            run(DATA, *args)
