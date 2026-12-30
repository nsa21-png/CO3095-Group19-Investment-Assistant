"""Equivalence partitioning. Tool: unittest.

Representative profiles and budget representations.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import recommended_asset_mix as split


class TestMixPartitions(unittest.TestCase):
    def test_levels_and_equivalent_representations(self):
        cases = [
            (" LOW ", {"bond": 70, "fund": 25, "share": 5}),
            ({"level": "meDium"}, {"bond": 40, "fund": 40, "share": 20}),
            ("high", {"bond": 15, "fund": 35, "share": 50}),
        ]
        for profile, percentages in cases:
            with self.subTest(profile=profile):
                self.assertEqual(split(profile)["percentages"], percentages)
                reference = split(profile, 12.35)
                for amount in ([10, 2.35], (Decimal("12.35"),)):
                    self.assertEqual(split(profile, amount), reference)

    def test_bad_profiles_and_budgets(self):
        for profile in (None, [], "", "fast", {"consistent": False}):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                split(profile)
        for amount in (True, {"GBP": 1}, [False], -4, 2.567, float("inf")):
            with self.subTest(budget=amount), self.assertRaises(ValueError):
                split("high", amount)
