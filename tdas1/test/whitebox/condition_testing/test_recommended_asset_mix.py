"""Condition testing. Tool: unittest.

Separate the predicates and check short circuit evaluation.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import recommended_asset_mix
from tdas1.path_checks import _traced


class TestMixConditions(unittest.TestCase):
    def test_unusable_or_zero(self):
        # H is amount is None. I compares to zero only if H was false.
        for value, expected in [(False, ["H+"]), (-8, ["H+"]),
                                (0.009, ["H+"]), (0, ["H-", "I+"]),
                                (Decimal("0.010"), ["H-", "I-"])]:
            with self.subTest(value=value):
                events = []
                traced = _traced(recommended_asset_mix, events)
                if value == Decimal("0.010"):
                    self.assertEqual(traced("medium", [value])["pence"]
                                     ["bond"], 1)
                    self.assertEqual(recommended_asset_mix(
                        "medium", [value])["pence"]["bond"], 1)
                else:
                    for function in (traced, recommended_asset_mix):
                        with self.assertRaises(ValueError):
                            function("medium", [value])
                actual = [tag for tag in events if tag[0] in "HI"]
                self.assertEqual(actual, expected)

    def test_consistency_is_checked_before_the_level(self):
        for flag in (None, False, 1):
            with self.subTest(flag=flag):
                with self.assertRaisesRegex(ValueError, "inconsistent"):
                    recommended_asset_mix({"consistent": flag})
        with self.assertRaisesRegex(ValueError, "text risk"):
            recommended_asset_mix({"consistent": True})
        profile = {"level": "high"}
        self.assertEqual(recommended_asset_mix(profile, 10)["level"], "high")
