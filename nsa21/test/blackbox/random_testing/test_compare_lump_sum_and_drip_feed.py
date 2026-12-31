"""NED-09 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return one valid value for each input."""
        months = self.random.randint(2, 60)
        return [round(self.random.uniform(100, 100000), 2), months,
                round(self.random.uniform(-10, 20), 1),
                round(self.random.uniform(0, 8), 1),
                round(self.random.uniform(0, 80), 1),
                self.random.randint(1, months)]

    def test_values_match_a_second_method(self):
        """Expected: the units bought by each payment x the last price."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            amount, months, growth, interest, fall, fall_month = inputs
            prices = [1]
            for month in range(1, months + 1):
                change = (1 + growth / 100) ** (1 / 12)
                if fall and month == fall_month:
                    change = 1 - fall / 100
                prices.append(prices[-1] * change)
            units = 0
            for month in range(months):
                payment = amount / months * (1 + interest / 100) ** (
                    month / 12)
                units += payment / prices[month]
            with self.subTest(inputs=inputs):
                result = compare_lump_sum_and_drip_feed(*inputs)
                self.assertAlmostEqual(
                    amount * prices[-1], result["lump_sum"], delta=0.01)
                self.assertAlmostEqual(
                    units * prices[-1], result["drip_feed"], delta=0.01)

    def test_lowest_values(self):
        """Expected: never above the start or the end value.

        Without growth, drip-feeding never falls lower than the lump sum.
        """
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = compare_lump_sum_and_drip_feed(*inputs)
                self.assertLessEqual(result["lump_sum_lowest"],
                                     min(inputs[0], result["lump_sum"]))
                self.assertLessEqual(result["drip_feed_lowest"],
                                     min(inputs[0], result["drip_feed"]))
                inputs[2] = 0
                result = compare_lump_sum_and_drip_feed(*inputs)
                self.assertGreaterEqual(result["drip_feed_lowest"],
                                        result["lump_sum_lowest"])

    def test_no_change_gives_the_same_value(self):
        """Expected: same, with no growth, interest or fall."""
        for _ in range(RUNS):
            amount, months, *_ = self.random_inputs()
            with self.subTest(amount=amount, months=months):
                result = compare_lump_sum_and_drip_feed(
                    amount, months, 0, 0, 0, 1)
                self.assertEqual("same", result["ahead"])
                self.assertEqual(amount, result["drip_feed"])

    def test_fall_after_the_last_month_is_rejected(self):
        """Expected: ValueError."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            inputs[5] = inputs[1] + self.random.randint(1, 60)
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, compare_lump_sum_and_drip_feed, *inputs)


if __name__ == "__main__":
    unittest.main()
