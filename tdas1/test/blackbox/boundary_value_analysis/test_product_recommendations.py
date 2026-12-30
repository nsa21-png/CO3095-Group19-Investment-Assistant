"""Boundary value analysis. Tool: unittest.

Check the penny just below, at and above a whole unit boundary.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import product_recommendations


class TestOfferLimits(unittest.TestCase):
    def test_first_and_second_unit(self):
        quote = {"A": {"kind": "fund", "price": Decimal("9.99")}}
        for pennies, units, remaining in [(998, 0, 998), (999, 1, 0),
                                          (1000, 1, 1), (1997, 1, 998),
                                          (1998, 2, 0), (1999, 2, 1)]:
            mix = {"pence": {"fund": pennies, "share": 0, "bond": 0}}
            with self.subTest(pennies=pennies):
                pick = product_recommendations(quote, mix)["fund"]
                self.assertEqual(pick["code"], "A" if units else None)
                self.assertEqual(pick["units"], units)
                self.assertEqual(pick["left_pence"], remaining)

    def test_smallest_quote_and_budget(self):
        mix = {"pence": {"fund": 1, "share": 0, "bond": 0}}
        quote = {"A": {"kind": "fund", "price": 0}}
        self.assertEqual(product_recommendations(quote, mix)["fund"]
                         ["left_pence"], 1)
        quote["A"]["price"] = 0.01
        self.assertEqual(product_recommendations(quote, mix)["fund"]
                         ["units"], 1)
        for invalid in (-0.01, 0.001):
            quote["A"]["price"] = invalid
            with self.assertRaises(ValueError):
                product_recommendations(quote, mix)

    def test_limits_and_price_ties(self):
        offers = {"A": dict(kind="bond", price=0.60),
                  "B": dict(kind="bond", price=0.60)}
        # Compare one penny below, at and one penny above the first quote.
        for price, code in [(0.59, "A"), (0.60, "A"), (0.61, "B")]:
            offers["B"]["price"] = price
            split = {"pence": dict(bond=100, fund=0, share=0)}
            self.assertEqual(product_recommendations(offers, split)["bond"]
                             ["code"], code)
        for limit in (-1, 0, 0.5, 1):
            split = {"pence": dict(bond=limit, fund=0, share=0)}
            with self.subTest(limit=limit):
                if limit == 1:
                    pick = product_recommendations(offers, split)["bond"]
                    self.assertEqual(pick["left_pence"], 1)
                else:
                    with self.assertRaises(ValueError):
                        product_recommendations(offers, split)
