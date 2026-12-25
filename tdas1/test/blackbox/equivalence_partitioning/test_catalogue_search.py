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

    def test_invalid_inputs(self):
        with self.assertRaises(TypeError):
            run(DATA, None)
        for args in [("", "cash"), ("", None, -1), ("", None, 1, 0),
                     ("", None, 0, False)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                run(DATA, *args)
        bad = {"X": {"name": "Fault", "kind": "bond", "price": -1}}
        with self.assertRaises(ValueError):
            run(bad)

    def test_filter_outcomes(self):
        self.assertEqual(run({}), {})
        self.assertEqual(run(DATA), DATA)
        self.assertEqual(run(DATA, "xx"), {})
        self.assertEqual(list(run(DATA, "S", "share")), ["S"])
        self.assertEqual(list(run(DATA, "growth")), ["F"])
        self.assertEqual(list(run(DATA, "", None, 1, 99)), ["F"])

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
