"""Statement coverage. Tool: unittest.

Run every result assignment, skip and error message.
"""

import unittest

from investment_assistant.products import product_recommendations as choose


class TestOfferStatements(unittest.TestCase):
    def test_result_construction(self):
        data = {
            "A": dict(kind="other"),
            "B": dict(kind="share", price=0),
            "C": dict(kind="bond", price=150),
            "D": dict(kind="fund", price=1.15),
            "E": dict(kind="fund", price=3.00),
        }
        mix = {"pence": dict(bond=10, share=0, fund=350)}
        actual = choose(data, mix)
        self.assertEqual(actual["fund"], dict(code="D", units=3, left_pence=5))
        self.assertEqual(actual["bond"]["left_pence"], 10)
        self.assertIsNone(actual["share"]["code"])

    def test_guard_messages(self):
        limits = dict(fund=0, bond=0, share=0)
        valid = {"pence": dict(limits, fund=100)}
        cases = [
            ([], valid, "catalogue"),
            ({}, None, "asset mix"),
            ({}, {}, "bonds"),
            ({}, {"pence": dict(limits, share=True)}, "whole pennies"),
            ({}, {"pence": dict(limits, bond=-1)}, "negative"),
            ({}, {"pence": limits}, "Supply an amount"),
            ({"": {}}, valid, "code"),
            ({"Q": []}, valid, "entry"),
        ]
        for bad in (False, 1.003, -4):
            cases.append(({"B": dict(kind="bond", price=bad)}, valid,
                          "product price"))
        for catalog, mix, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    choose(catalog, mix)
