"""Random testing. Tool: unittest.

Seeded checks of the exact quotas and remainder priorities.
"""

import unittest
from decimal import Decimal
from random import Random

from investment_assistant.products import recommended_asset_mix as split


class TestRandomMix(unittest.TestCase):
    def test_random_quota_properties(self):
        rng = Random(2201)
        for trial in range(120):
            level = rng.choice(["low", "medium", "high"])
            size = rng.randrange(12)
            inputs = [rng.randrange(1, 100000) for _ in range(size)]
            profile = rng.choice([level, {"level": level}])
            result = split(profile, [Decimal(i) / 100 for i in inputs])
            weights, pence = result["percentages"], result["pence"]
            with self.subTest(trial=trial):
                self.assertEqual(sum(weights.values()), 100)
                self.assertEqual(sum(pence.values()), sum(inputs))
                # Each allocation must be within one penny of its quota.
                errors = [100 * pence[k] - sum(inputs) * weights[k]
                          for k in weights]
                self.assertLess(max(map(abs, errors)), 100)
                self.assertLessEqual(max(errors) - min(errors), 100)

    def test_reject_random_single_faults(self):
        rng = Random(2202)
        for trial in range(60):
            value = rng.randint(1, 500)
            profile, budget = rng.choice([
                (str(value), 1), ({"consistent": False}, value),
                (None, value), ("low", str(value)), ("medium", [value, True]),
                ("high", -value), ("low", value + 0.001), ("low", [0]),
            ])
            with self.subTest(trial=trial), self.assertRaises(ValueError):
                split(profile, budget)
