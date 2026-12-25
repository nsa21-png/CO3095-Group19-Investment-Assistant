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

    def test_penny_edges(self):
        data = {"X": {"name": "Exact", "kind": "fund", "price": 9.99}}
        self.assertEqual(run(data, minimum=9.99, maximum=9.99), data)
        self.assertEqual(run(data, maximum=9.98), {})
        self.assertEqual(run(data, minimum=10), {})
        for invalid in (-0.01, 9.999, float("nan"), True, "9.99"):
            with self.subTest(limit=invalid), self.assertRaises(ValueError):
                run(data, maximum=invalid)

    def test_loop_exits(self):
        bad = {"X": {"name": "Bad", "kind": "bond", "price": -0.01}}
        with self.assertRaises(ValueError):
            run(dict(DATA, **bad))
        for args in [("", "cash"), ("", None, 0, 0.001),
                     ("", None, -0.01), ("", None, 1, 0)]:
            with self.assertRaises(ValueError):
                run({}, *args)
        with self.assertRaises(TypeError):
            run({}, None)
        self.assertEqual(run(DATA, "miss", "share"), {})
