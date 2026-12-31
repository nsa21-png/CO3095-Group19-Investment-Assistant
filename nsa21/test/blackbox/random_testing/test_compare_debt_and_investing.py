"""NED-08 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import compare_debt_and_investing

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return one valid value for each input."""
        return [round(self.random.uniform(100, 20000), 2),
                round(self.random.uniform(0, 40), 1),
                round(self.random.uniform(0, 500), 2),
                round(self.random.uniform(1, 500), 2),
                round(self.random.uniform(-5, 15), 1),
                self.random.randint(1, 10)]

    def test_higher_rate_wins(self):
        """Expected: the advice never goes against the higher rate."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                advice = compare_debt_and_investing(*inputs)["advice"]
                if inputs[1] >= inputs[4]:
                    self.assertNotEqual("invest", advice)
                if inputs[1] <= inputs[4]:
                    self.assertNotEqual("pay off debt", advice)

    def test_no_interest_or_growth(self):
        """Expected: all the money paid in less the debt, both ways."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            inputs[1] = inputs[4] = 0
            with self.subTest(inputs=inputs):
                result = compare_debt_and_investing(*inputs)
                worth = 12 * inputs[5] * (inputs[2] + inputs[3]) - inputs[0]
                self.assertAlmostEqual(worth, result["debt_first"], places=2)
                self.assertEqual("no difference", result["advice"])

    def test_paying_off_debt_first_is_never_slower(self):
        """Expected: cleared in the same month or sooner."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = compare_debt_and_investing(*inputs)
                if result["invest_first_cleared"] is not None:
                    self.assertLessEqual(result["debt_first_cleared"],
                                         result["invest_first_cleared"])

    def test_no_spare_money_is_rejected(self):
        """Expected: ValueError when spare money is 0 or less."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            inputs[3] = -self.random.uniform(0, 500)
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, compare_debt_and_investing, *inputs)


if __name__ == "__main__":
    unittest.main()
