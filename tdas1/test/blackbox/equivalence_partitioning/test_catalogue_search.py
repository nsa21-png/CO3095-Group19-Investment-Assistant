"""Equivalence partitioning. Tool: unittest.

Group by match source, product class and rejected input class.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import catalogue_search

PRODUCTS = {
    "UK1": dict(name="Severn", kind="share", price=8.55),
    "UK2": dict(name="Hills", kind="fund", price=Decimal("15.50")),
    "EU1": dict(name="Euro", kind="bond", price=25),
}


class TestSearchPartitions(unittest.TestCase):
    def test_text_and_type_partitions(self):
        cases = [
            ("  ", None, ["UK1", "UK2", "EU1"]),  # blank
            ("  uK ", None, ["UK1", "UK2"]),  # code
            ("hIL", "fund", ["UK2"]),  # name
            ("euro", "share", []),  # excluded by type
            ("sky", None, []),  # absent
        ]
        for text, kind, codes in cases:
            with self.subTest(text=text, kind=kind):
                self.assertEqual(list(catalogue_search(PRODUCTS, text, kind)),
                                 codes)

    def test_unbounded_bounded_and_invalid_filters(self):
        selected = catalogue_search(PRODUCTS, minimum=10, maximum=20)
        self.assertEqual(list(selected), ["UK2"])
        with self.assertRaises(TypeError):
            catalogue_search(PRODUCTS, query=None)
        for arguments in [dict(kind="cash"), dict(minimum=-2),
                          dict(maximum=False), dict(minimum=12, maximum=7)]:
            with self.subTest(args=arguments), self.assertRaises(ValueError):
                catalogue_search(PRODUCTS, **arguments)
        with self.assertRaises(ValueError):
            catalogue_search({"X": dict(name="Bad quote", price=3.456)})
