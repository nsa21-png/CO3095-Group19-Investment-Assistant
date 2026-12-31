"""Equivalence partitioning. Tool: unittest.

Check usable offers, unavailable products and invalid requests.
"""

import unittest
from copy import deepcopy

from investment_assistant.products import product_recommendations as choose
from investment_assistant.products import recommended_asset_mix


class TestOfferClasses(unittest.TestCase):
    def test_awards_are_isolated_by_category(self):
        mix = recommended_asset_mix("low", 100)
        catalogue = {
            "A": {"kind": "bond", "price": 12},
            "B": {"kind": "bond", "price": 7},
            "C": {"kind": "fund", "price": 26},
            "D": {"kind": "share", "price": 0},
            "E": {"kind": "cash", "price": 1},
        }
        original = deepcopy((catalogue, mix))
        result = choose(catalogue, mix)
        self.assertEqual(result["bond"]["code"], "B")
        self.assertEqual(result["fund"]["left_pence"], 2500)
        self.assertIsNone(result["share"]["code"])
        self.assertEqual(original, (catalogue, mix))

    def test_unusable_allocations(self):
        for bad in (None, {}, {"pence": {"fund": 100}},
                    recommended_asset_mix("medium")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                choose({}, bad)
        for amount in (True, -1, 2.5, "5"):
            split = dict(bond=1, share=1, fund=amount)
            with self.subTest(n=amount), self.assertRaises(ValueError):
                choose({}, {"pence": split})

    def test_malformed_catalogues(self):
        mix = recommended_asset_mix("high", 10)
        for data in ([], {2: {}}, {" ": {}}, {"X": None},
                     {"X": {"kind": "fund"}}, {"X": dict(kind="fund",
                                                         price=-3)},
                     {"Y": dict(kind="bond", price=0.004)}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                choose(data, mix)
