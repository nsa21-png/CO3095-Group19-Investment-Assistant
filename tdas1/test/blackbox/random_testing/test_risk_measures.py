"""Random testing. Tool: unittest.

Compare seeded samples against a direct search over all earlier peaks.
"""

import unittest
from decimal import Decimal
from math import sqrt
from random import Random

from investment_assistant.products import risk_measures


class TestRandomHistories(unittest.TestCase):
    def test_all_peak_and_trough_pairs(self):
        rng = Random(2406)
        for run in range(120):
            prices = [rng.randint(1, 10000) for _ in range(rng.randint(2, 16))]
            if run % 7 == 0:
                prices[-1] = 0
            changes = [100 * (y - x) / x for x, y in zip(prices, prices[1:])]
            mean = sum(changes) / len(changes)
            spread = sqrt(sum((v - mean) ** 2 for v in changes) / len(changes))
            worst = max(100 * (p - q) / p for i, p in enumerate(prices[:-1])
                        for q in prices[i:])
            with self.subTest(run=run):
                report = risk_measures([Decimal(p) / 100 for p in prices])
                self.assertAlmostEqual(report["max_drawdown_pct"], worst,
                                       delta=0.005001)
                self.assertAlmostEqual(report["volatility_pct"], spread,
                                       delta=0.005001)
                self.assertAlmostEqual(report["worst_return_pct"],
                                       min(changes), delta=0.005001)
                self.assertEqual(report["down_periods"],
                                 sum(v < 0 for v in changes))

    def test_seeded_bad_inputs(self):
        rng = Random(2604)
        for run in range(90):
            price = rng.randint(1, 1000)
            data = rng.choice([price, [], [0, price], [None, price],
                               [price, -1], [price, 0, price], [price, False],
                               [price, 0.003]])
            with self.subTest(run=run), self.assertRaises(ValueError):
                risk_measures(data)
