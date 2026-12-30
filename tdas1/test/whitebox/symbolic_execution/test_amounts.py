"""Symbolic execution. Tool: unittest.

One shared decision subtree for both prices and thresholds.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import _pounds
from tdas1.path_checks import _traced


class TestPriceConversion(unittest.TestCase):
    def test_pound_partitions(self):
        paths = [
            (False, "A+", None),
            (float("inf"), "A- B+", None),
            (-1, "A- B- C+", None),
            (9.99, "A- B- C- D-", Decimal("9.99")),
            (9.991, "A- B- C- D+ E+", None),
            (Decimal("9.990"), "A- B- C- D+ E-", Decimal("9.99")),
        ]
        events = []
        traced = _traced(_pounds, events)
        for value, path, expected in paths:
            with self.subTest(path=path):
                events.clear()
                self.assertEqual(_pounds(value), expected)
                self.assertEqual(traced(value), expected)
                self.assertEqual(events, path.split())
