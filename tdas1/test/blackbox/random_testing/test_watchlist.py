"""Random testing. Tool: unittest.

Compare a repeatable stream of requests with an ordered dictionary.
"""

import unittest
from random import Random

from investment_assistant.products import watchlist


class TestRandomWatchlist(unittest.TestCase):
    def test_random_sequence_preserves_membership_and_order(self):
        rng = Random(20)
        data = {str(i): {} for i in range(12)}
        current, expected = [], {}
        for step in range(250):
            action = rng.choices(["add", "remove", "view", "clear"],
                                 weights=[5, 3, 1, 1])[0]
            code = None
            if action in ("add", "remove"):
                code = rng.choice(list(data))
            with self.subTest(step=step, action=action, code=code):
                if action == "add":
                    expected[code] = None
                elif action == "remove":
                    expected.pop(code, None)
                elif action == "clear":
                    expected.clear()
                current = watchlist(data, current, action, code)
                self.assertEqual(current, list(expected))

    def test_random_corrupted_requests(self):
        rng = Random(200)
        for step in range(60):
            saved = rng.choices("ABCD", k=rng.randrange(15))
            value = rng.choice([None, 1, "", "  "])
            damaged = saved.copy()
            damaged.insert(rng.randrange(len(saved) + 1), value)
            args = rng.choice([(damaged,), (saved, "add", value),
                               (saved, "add", "X" + str(step)),
                               (saved, "view", "A"), (saved, str(step))])
            with self.subTest(step=step), self.assertRaises(ValueError):
                watchlist({}, *args)
