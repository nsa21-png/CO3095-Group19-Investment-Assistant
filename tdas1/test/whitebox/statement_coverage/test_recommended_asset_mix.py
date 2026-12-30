"""Statement coverage. Tool: unittest.

Execute the allocation, copying and error statements.
"""

import unittest

from investment_assistant.products import recommended_asset_mix


class TestMixStatements(unittest.TestCase):
    def test_split_a_budget_and_return_independent_copies(self):
        original = {"level": " LOW "}
        result = recommended_asset_mix(original, 0.03)
        self.assertEqual(result["pence"], {"bond": 2, "fund": 1, "share": 0})
        self.assertEqual(result["level"], "low")
        self.assertEqual(original["level"], " LOW ")
        result["percentages"]["bond"] = 0
        fresh = recommended_asset_mix("low", (1, 2))
        self.assertEqual(fresh["percentages"]["bond"], 70)

    def test_validation_messages(self):
        cases = [
            ({"consistent": False}, [], "inconsistent"),
            ({"level": 1}, [], "text risk level"),
            ("medium-high", [], "Choose low"),
            ("low", None, "list of amounts"),
            ("high", [1, "2"], "whole pennies"),
            ("low", -5, "whole pennies"),
            ("medium", 1.234, "whole pennies"),
        ]
        for profile, budget, message in cases:
            with self.subTest(profile=profile, budget=budget):
                with self.assertRaisesRegex(ValueError, message):
                    recommended_asset_mix(profile, budget)
