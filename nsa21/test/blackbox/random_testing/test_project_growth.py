"""NED-01 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8. A fixed seed makes every run the
same. Random inputs have no fixed expected value, so the tests check
properties that must always hold.
"""

import random
import unittest

from investment_assistant.calculators import project_growth

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self, low_rate, high_rate):
        """Return a random valid lump sum, contribution, rate and years."""
        return (
            round(self.random.uniform(1, 100000), 2),
            round(self.random.uniform(1, 2000), 2),
            round(self.random.uniform(low_rate, high_rate), 2),
            self.random.randint(1, 60),
        )

    def test_positive_rate_gives_gain(self):
        """Expected: a gain whenever the rate is 1% or more."""
        for _ in range(RUNS):
            inputs = self.random_inputs(1, 100)
            with self.subTest(inputs=inputs):
                self.assertEqual("gain", project_growth(*inputs)["outcome"])

    def test_negative_rate_gives_loss(self):
        """Expected: a loss whenever the rate is -1% or less."""
        for _ in range(RUNS):
            inputs = self.random_inputs(-99, -1)
            with self.subTest(inputs=inputs):
                self.assertEqual("loss", project_growth(*inputs)["outcome"])

    def test_growth_is_final_value_minus_total_paid_in(self):
        """Expected: the three totals agree, with one balance per year."""
        for _ in range(RUNS):
            inputs = self.random_inputs(-99, 20)
            with self.subTest(inputs=inputs):
                result = project_growth(*inputs)
                self.assertAlmostEqual(
                    result["final_value"] - result["total_paid_in"],
                    result["growth"], places=2)
                self.assertEqual(inputs[3], len(result["yearly_balances"]))

    def test_paying_earlier_is_better_when_rate_is_positive(self):
        """Expected: paying at the start of the month gives more."""
        for _ in range(RUNS):
            inputs = self.random_inputs(1, 20)
            with self.subTest(inputs=inputs):
                end = project_growth(*inputs)["final_value"]
                start = project_growth(*inputs, True)["final_value"]
                self.assertGreater(start, end)

    def test_invalid_years_are_rejected(self):
        """Expected: ValueError for years outside 1 to 60."""
        for _ in range(RUNS):
            years = self.random.choice([
                self.random.randint(-1000, 0),
                self.random.randint(61, 1000),
            ])
            with self.subTest(years=years):
                with self.assertRaises(ValueError):
                    project_growth(1000, 100, 5, years)


if __name__ == "__main__":
    unittest.main()
