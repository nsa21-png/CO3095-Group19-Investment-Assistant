"""Random testing. Tool: unittest.

Use a fixed seed and an independent model based on integer pennies.
"""

import unittest
from random import Random

from investment_assistant.products import catalogue_search


class TestRandomSearch(unittest.TestCase):
    def test_random_prices_products_and_filters(self):
        rng = Random(19)
        types = ["bond", "share", "fund"]
        for trial in range(80):
            rows, expected = {}, []
            wanted = rng.choice(types + [None])
            low, high = sorted(rng.sample(range(1500), 2))
            query = rng.choice(["", "Oak", "Elm", "UK"])
            for index in range(15):
                kind = rng.choice(types)
                name = rng.choice(["Oak", "Elm"])
                code = rng.choice(["UK", "EU"]) + str(index)
                pennies = rng.randrange(1500)
                rows[code] = dict(name=name, kind=kind, price=pennies / 100)
                if (wanted in (None, kind) and low <= pennies <= high
                        and query in ("", name, code[:2])):
                    expected.append(code)
            with self.subTest(trial=trial):
                found = catalogue_search(rows, query.lower(), wanted,
                                         low / 100, high / 100)
                self.assertEqual(list(found), expected)

    def test_random_corrupted_filter(self):
        rng = Random(190)
        for _ in range(50):
            key = rng.choice(["minimum", "maximum", "kind", "query"])
            value = rng.choice([False, -rng.randint(1, 100), 0.005])
            error = TypeError if key == "query" else ValueError
            with self.subTest(key=key, value=value), self.assertRaises(error):
                catalogue_search({}, **{key: value})
