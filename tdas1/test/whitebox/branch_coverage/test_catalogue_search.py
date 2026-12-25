"""Tests for issue #19."""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_branch(self):
        args = ("", None, 1, 99)
        self.assertEqual("".join(run(DATA, *args)), "F")
        args = ("f",)
        self.assertEqual("".join(run(DATA, *args)), "F")
