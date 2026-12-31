"""Random testing. Tool: unittest.

Count pairs of pennies in different symbols as an independent score check.
"""

import unittest
from fractions import Fraction
from itertools import combinations
from random import Random

from investment_assistant.products import diversification_score


class TestRandomScores(unittest.TestCase):
    def test_pair_weights_and_scale(self):
        rng = Random(2507)
        for trial in range(100):
            size = rng.randint(1, 25)
            lots = [(rng.choice("ABCDE"), rng.randint(1, 500))
                    for _ in range(size)]
            pairs = sum(x * y for (a, x), (b, y) in combinations(lots, 2)
                        if a != b)
            total = sum(amount for _, amount in lots)
            expected = float(round(Fraction(200 * pairs, total ** 2), 2))
            rows = [dict(symbol=s, value=v) for s, v in lots]
            with self.subTest(trial=trial):
                result = diversification_score(rows)
                self.assertEqual(result["score"], expected)
                rng.shuffle(rows)
                for row in rows:
                    row["value"] *= 17
                scaled = diversification_score(rows)
                for key in ("score", "largest_pct", "concentrated", "symbols"):
                    self.assertEqual(result[key], scaled[key])

    def test_corrupt_a_random_row(self):
        rng = Random(7025)
        for trial in range(60):
            size = rng.randint(2, 30)
            rows = [dict(symbol=f"F{i}", value=rng.randint(0, 100))
                    for i in range(size)]
            index = rng.randrange(size)
            rows[index] = rng.choice([
                None, dict(symbol="", value=4), dict(symbol=False, value=1),
                dict(symbol="V", value=-rng.randint(1, 100)),
            ])
            with self.subTest(trial=trial, index=index):
                with self.assertRaises(ValueError):
                    diversification_score(rows)
