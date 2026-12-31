"""Equivalence partitioning. Tool: unittest.

Separate flat, rising, falling, mixed and malformed histories.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import risk_measures


class TestHistoryClasses(unittest.TestCase):
    def test_constant_rates(self):
        for values, worst, drop in [([4, 4, 4], 0, 0),
                                    ((3, 6, 12), 100, 0),
                                    ([4, 2, 1], -50, 75)]:
            with self.subTest(values=values):
                report = risk_measures(values)
                self.assertEqual(report["volatility_pct"], 0)
                self.assertEqual(report["worst_return_pct"], worst)
                self.assertEqual(report["max_drawdown_pct"], drop)

    def test_product_or_portfolio_scale(self):
        prices = [Decimal("10"), 9, 9.90]
        totals = [10000, 9000, 9900]
        expected = {"down_periods": 1, "periods": 2, "volatility_pct": 10,
                    "max_drawdown_pct": 10, "worst_return_pct": -10}
        self.assertEqual(risk_measures(prices), expected)
        self.assertEqual(risk_measures(totals), expected)

    def test_unusable_series(self):
        for values in (None, "12", (2,), [True, 2], [0, 1],
                       [2, 0, 1], [2, None], [2, -1], [2, 0.005],
                       [Decimal("NaN"), 2], [2, float("inf")]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                risk_measures(values)
