"""NED-04 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import compare_platform_costs

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return a random valid balance, trades and 2 to 10 platforms."""
        platforms = [
            (f"Platform {number}",
             round(self.random.uniform(0, 10), 2),
             round(self.random.uniform(0, 200), 2),
             round(self.random.uniform(0, 15), 2),
             self.random.choice([0, round(self.random.uniform(1, 500), 2)]))
            for number in range(self.random.randint(2, 10))]
        return (round(self.random.uniform(1, 100000), 2),
                self.random.randint(0, 100), platforms)

    def test_costs_are_in_order(self):
        """Expected: every platform listed once, cheapest first."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = compare_platform_costs(*inputs)
                costs = [cost for _, cost in result["costs"]]
                self.assertEqual(sorted(costs), costs)
                self.assertCountEqual([p[0] for p in inputs[2]],
                                      [p[0] for p in result["costs"]])
                self.assertAlmostEqual(
                    max(costs) - min(costs), result["saving"], places=2)

    def test_order_typed_in_does_not_matter(self):
        """Expected: the same costs when the platforms are reversed."""
        for _ in range(RUNS):
            balance, trades, platforms = self.random_inputs()
            with self.subTest(platforms=platforms):
                first = compare_platform_costs(balance, trades, platforms)
                second = compare_platform_costs(
                    balance, trades, platforms[::-1])
                self.assertEqual(
                    dict(first["costs"]), dict(second["costs"]))
                self.assertEqual(first["saving"], second["saving"])

    def test_a_cap_never_adds_to_the_cost(self):
        """Expected: a capped platform costs no more than without a cap."""
        for _ in range(RUNS):
            balance, trades, platforms = self.random_inputs()
            _, percent, flat, trade, _ = platforms[0]
            cap = round(self.random.uniform(1, 500), 2)
            with self.subTest(balance=balance, percent=percent, cap=cap):
                costs = dict(compare_platform_costs(balance, trades, [
                    ("Capped", percent, flat, trade, cap),
                    ("No cap", percent, flat, trade, 0)])["costs"])
                self.assertLessEqual(costs["Capped"], costs["No cap"])

    def test_invalid_fees_are_rejected(self):
        """Expected: ValueError for one random fee below 0."""
        for _ in range(RUNS):
            balance, trades, platforms = self.random_inputs()
            fees = [1, 1, 1, 1]
            fees[self.random.randrange(4)] = -self.random.uniform(0.01, 50)
            with self.subTest(fees=fees):
                self.assertRaises(
                    ValueError, compare_platform_costs, balance, trades,
                    platforms[:1] + [("Bad", *fees)])


if __name__ == "__main__":
    unittest.main()
