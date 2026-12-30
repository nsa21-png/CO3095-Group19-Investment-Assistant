"""Loop testing. Tool: unittest.

Vary the lengths of the two loops independently.
"""

import unittest

from investment_assistant.products import recommended_asset_mix


class TestMixLoops(unittest.TestCase):
    def test_pool_zero_one_two_three_and_ten_deposits(self):
        for size in (0, 1, 2, 3, 10):
            deposits = list(range(1, size + 1))
            with self.subTest(size=size):
                split = recommended_asset_mix("high", deposits)
                self.assertEqual(sum(split["pence"].values()),
                                 50 * size * (size + 1))
                self.assertEqual(deposits, list(range(1, size + 1)))

    def test_error_at_first_middle_or_last_position(self):
        for position in (0, 4, 9):
            amounts = [1] * 10
            amounts[position] = -1
            with self.subTest(index=position), self.assertRaises(ValueError):
                recommended_asset_mix({"level": "low"}, amounts)

    def test_remainder_loop_zero_one_two(self):
        # Three categories can leave at most two unassigned pennies.
        for amount, expected in [(0.05, (2, 2, 1)), (0.01, (1, 0, 0)),
                                 (0.02, (1, 1, 0))]:
            with self.subTest(amount=amount):
                cents = recommended_asset_mix("medium", amount)["pence"]
                self.assertEqual(tuple(cents[key] for key in
                                       ("bond", "fund", "share")), expected)
