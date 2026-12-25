"""Tests for issue #19."""

import inspect
import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_mutant_1(self):
        source = inspect.getsource(run)
        old = "price < minimum"
        new = "price <= minimum"
        self.assertEqual(source.count(old), 1)
        namespace = {}
        exec(source.replace(old, new), namespace)
        mutant = namespace[run.__name__]
        expected = ["F"]
        self.assertEqual(list(run(DATA, "", None, 99, 99)), expected)
        self.assertNotEqual(list(mutant(DATA, "", None, 99, 99)), expected)

    def test_mutant_2(self):
        source = inspect.getsource(run)
        old = "price > maximum"
        new = "price >= maximum"
        self.assertEqual(source.count(old), 1)
        namespace = {}
        exec(source.replace(old, new), namespace)
        mutant = namespace[run.__name__]
        expected = ["S"]
        self.assertEqual(list(run(DATA, "", None, 100, 100)), expected)
        self.assertNotEqual(list(mutant(DATA, "", None, 100, 100)), expected)
