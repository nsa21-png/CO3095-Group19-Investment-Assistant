"""Random testing. Tool: unittest.

Compare repeatable random catalogues to a small exhaustive search.
"""

import unittest
from random import Random

from investment_assistant.products import product_recommendations as choose


class TestRandomOffers(unittest.TestCase):
    def test_best_whole_unit_fit(self):
        rng = Random(2305)
        for run in range(100):
            limits = dict(bond=0, fund=rng.randint(1, 250), share=0)
            prices = [rng.randrange(300) for _ in range(rng.randrange(14))]
            data = {str(i): dict(kind="fund", price=p / 100)
                    for i, p in enumerate(prices)}
            # Enumerate affordable spend for each offer, including no spend.
            best = (None, 0, limits["fund"])
            for i, price in enumerate(prices):
                if price:
                    for units in range(1, limits["fund"] + 1):
                        left = limits["fund"] - units * price
                        if 0 <= left < best[2]:
                            best = str(i), units, left
            with self.subTest(run=run):
                pick = choose(data, {"pence": limits})["fund"]
                self.assertEqual((pick["code"], pick["units"],
                                  pick["left_pence"]), best)

    def test_corrupted_entry_at_random_position(self):
        rng = Random(2350)
        mix = {"pence": dict(bond=50, fund=60, share=40)}
        for run in range(60):
            items = {str(i): dict(kind="bond", price=0.05) for i in range(10)}
            fault = rng.choice([None, {}, " ", -2, 0.004, False])
            position = str(rng.randrange(10))
            if fault is None:
                items[position] = None
            else:
                items[position]["price"] = fault
            with self.subTest(run=run), self.assertRaises(ValueError):
                choose(items, mix)

    def test_random_budget_faults(self):
        rng = Random(2306)
        for i in range(70):
            healthy = dict(bond=10, share=10, fund=10)
            key = rng.choice(list(healthy))
            damaged = healthy.copy()
            damaged[key] = rng.choice([True, -1, 0.75])
            bad = rng.choice([{"pence": damaged}, {}, True,
                              {"pence": dict.fromkeys(healthy, 0)},
                              {"pence": {key: 10}}])
            with self.subTest(run=i), self.assertRaises(ValueError):
                choose({}, bad)
