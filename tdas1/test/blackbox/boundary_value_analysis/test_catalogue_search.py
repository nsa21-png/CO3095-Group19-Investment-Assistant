"""Boundary value analysis. Tool: unittest.

Use adjacent pennies around a closed interval and the price floor.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import catalogue_search


class TestSearchBoundaries(unittest.TestCase):
    def test_one_penny_around_each_limit(self):
        rows = {str(p): dict(name="Unit", price=Decimal(p) / 100)
                for p in range(998, 1003)}
        actual = catalogue_search(rows, minimum=9.99, maximum=10.01)
        self.assertEqual(list(actual), ["999", "1000", "1001"])

    def test_interval_collapses_then_reverses(self):
        rows = {"X": dict(name="Single", price=0)}
        self.assertEqual(catalogue_search(rows, maximum=0), rows)
        self.assertFalse(catalogue_search(rows, minimum=0.01))
        with self.assertRaises(ValueError):
            catalogue_search(rows, minimum=0.01, maximum=0)
        with self.assertRaises(ValueError):
            catalogue_search(rows, minimum=-0.01)

    def test_price_precision_boundary(self):
        for value in (Decimal("9.990"), 9.99):
            row = {"Y": dict(name="Unit", price=value)}
            self.assertEqual(catalogue_search(row), row)
        with self.assertRaises(ValueError):
            catalogue_search({"Y": dict(name="Unit", price=9.991)})
