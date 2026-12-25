"""Tests for issue #19."""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_condition(self):
        args = ("", None, False)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ("", None, 0, 1.5)
        with self.assertRaises(ValueError):
            run(DATA, *args)
        args = ("gilts",)
        self.assertEqual("".join(run(DATA, *args)), "B")
