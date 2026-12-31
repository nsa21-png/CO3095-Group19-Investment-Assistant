"""Equivalence partitioning. Tool: unittest.

Compare ways of representing the same exposure and invalid value classes.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import diversification_score


class TestScorePartitions(unittest.TestCase):
    def test_same_positions_with_different_lot_sizes(self):
        whole = [dict(symbol="LSE.X", value=60), dict(symbol="Y", value=40)]
        split = (
            dict(symbol=" lse.x ", value=Decimal("15.000"), weight=95),
            dict(symbol="Y", value=40.0, weight=0),
            dict(symbol="LSE.X", value=45),
            dict(symbol="OLD", value=0),
        )
        first = diversification_score(whole)
        self.assertEqual(first["score"], 48)
        self.assertEqual(diversification_score(split), first)

    def test_amounts_that_cannot_be_valued(self):
        for value in ("12.50", False, None, float("inf"), Decimal("NaN"),
                      -20, Decimal("0.025")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                diversification_score([dict(symbol="A", value=value)])

    def test_bad_inputs_and_empty_positions(self):
        for data in ({}, (), [object()], [dict(value=2)],
                     [dict(symbol="X/Y", value=1)],
                     [dict(symbol="X", value=0)]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                diversification_score(data)
