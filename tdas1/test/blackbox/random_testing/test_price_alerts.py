"""Random testing. Tool: unittest.

Generate mixed rule batches and compare against signed differences.
"""

import unittest
from random import Random

from investment_assistant.products import price_alerts


class TestRandomAlerts(unittest.TestCase):
    def test_ordered_hits_for_random_snapshots(self):
        rng = Random(21)
        for trial in range(80):
            quotes = {c: rng.randrange(1, 500) for c in "BFS"}
            rows = {c: {"price": p / 100} for c, p in quotes.items()}
            rules, hits = [], {}
            for _ in range(rng.randrange(20)):
                code = rng.choice("BFS")
                sign = rng.choice([-1, 1])
                level = rng.randrange(501)
                rule = (code, "up" if sign == 1 else "down", level / 100)
                rules.extend([rule] * rng.randint(1, 3))
                if sign * (quotes[code] - level) >= 0:
                    hits[rule] = None
            with self.subTest(trial=trial):
                self.assertEqual(price_alerts(rows, rules), list(hits))

    def test_random_invalid_rule_or_price(self):
        rng = Random(210)
        for trial in range(50):
            price = rng.choice([False, -rng.randint(1, 99), 0.005])
            rule = ["A", "up", 3]
            quote = 1
            field = rng.randrange(4)
            if field == 3:
                quote = price
            else:
                rule[field] = ["XX", "?", price][field]
            with self.subTest(trial=trial), self.assertRaises(ValueError):
                price_alerts({"A": {"price": quote}}, [rule])
