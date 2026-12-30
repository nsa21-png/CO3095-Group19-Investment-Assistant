"""Branch coverage. Tool: unittest.

Cover validation, replacement, ties and every reason to skip an offer.
"""

import unittest

from investment_assistant.products import product_recommendations as run


class TestOfferBranches(unittest.TestCase):
    def test_best_offer_can_be_first_or_later(self):
        mix = {"pence": dict(fund=100, bond=100, share=25)}
        data = {
            "CASH": dict(kind="cash", price=1),
            "S": dict(kind="share", price=1),
            "Z": dict(kind="share", price=0),
            "F1": dict(kind="fund", price=0.60),
            "F2": dict(kind="fund", price=0.32),
            "F3": dict(kind="fund", price=0.80),
            "F4": dict(kind="fund", price=0.96),
            "B": dict(kind="bond", price=1),
        }
        self.assertEqual(run(data, mix), {
            "fund": dict(code="F2", units=3, left_pence=4),
            "bond": dict(code="B", units=1, left_pence=0),
            "share": dict(code=None, units=0, left_pence=25),
        })

    def test_all_rejection_branches(self):
        mix = {"pence": dict(fund=1, bond=0, share=0)}
        for bad in (0, {}, {"pence": {}}, {"pence": dict.fromkeys(
                mix["pence"], 0)}):
            with self.subTest(mix=bad), self.assertRaises(ValueError):
                run({}, bad)
        for bad in (False, -5, 2.3):
            with self.subTest(limit=bad), self.assertRaises(ValueError):
                run({}, {"pence": dict(mix["pence"], bond=bad)})
        for bad in ([], {False: {}}, {"  ": {}}, {"Q": 1}):
            with self.subTest(catalogue=bad), self.assertRaises(ValueError):
                run(bad, mix)
        for bad in (-1, None, 0.007):
            with self.subTest(price=bad), self.assertRaises(ValueError):
                run({"X": dict(kind="bond", price=bad)}, mix)

    def test_one_category_can_be_unfunded(self):
        mix = {"pence": dict(bond=0, fund=1, share=1)}
        result = run({"A": dict(kind="bond", price=0.01)}, mix)
        self.assertEqual(result["bond"], dict(code=None, units=0,
                                              left_pence=0))
