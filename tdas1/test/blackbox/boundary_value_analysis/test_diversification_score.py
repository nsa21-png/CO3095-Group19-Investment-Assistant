"""Boundary value analysis. Tool: unittest.

Move one penny either side of a majority without changing its display.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import diversification_score


class TestScoreBoundaries(unittest.TestCase):
    def test_majority_before_rounding(self):
        for delta in (-1, 0, 1):
            with self.subTest(pennies=delta):
                rows = [
                    dict(symbol="A", value=Decimal(50000 + delta) / 100),
                    dict(symbol="B", value=250),
                    dict(symbol="C", value=Decimal(25000 - delta) / 100),
                ]
                result = diversification_score(rows)
                self.assertEqual(result["largest_pct"], 50.0)
                self.assertIs(result["concentrated"], delta > 0)

    def test_first_penny_of_value(self):
        for amount in (-0.01, 0, 0.001):
            with self.subTest(value=amount), self.assertRaises(ValueError):
                diversification_score([dict(symbol="P", value=amount)])
        penny = diversification_score([dict(symbol="P", value=0.01)])
        self.assertEqual(penny["score"], 0)

    def test_symbol_length_limit(self):
        for length in (11, 12):
            row = dict(symbol="V" * length, value=8)
            actual = diversification_score([row])
            self.assertEqual(actual["largest_symbol"], row["symbol"])
        with self.assertRaises(ValueError):
            diversification_score([dict(symbol="V" * 13, value=8)])
