"""Tests for issue #19."""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_boundary(self):
        args = ("", None, 100, 100)
        self.assertEqual("".join(run(DATA, *args)), "S")
        args = ("", None, 101, 100)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ("", None, -1)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ("", None, 0, 0)
        self.assertEqual("".join(run(DATA, *args)), "B")
