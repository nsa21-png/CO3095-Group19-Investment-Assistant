"""NED-03 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import calculate_returns

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_investment(self):
        """Return a random amount and 1 to 60 random yearly values."""
        amount = round(self.random.uniform(1, 100000), 2)
        values = [round(self.random.uniform(0, 200000), 2)
                  for _ in range(self.random.randint(1, 60))]
        return amount, values

    def test_no_inflation_changes_nothing(self):
        """Expected: real returns equal ordinary returns at 0%."""
        for _ in range(RUNS):
            amount, values = self.random_investment()
            with self.subTest(amount=amount, values=values):
                result = calculate_returns(amount, values, 0)
                self.assertEqual(result["annualised_return"],
                                 result["real_annualised_return"])
                self.assertEqual(result["total_return"],
                                 result["real_total_return"])

    def test_inflation_lowers_real_returns(self):
        """Expected: the real return is never above the ordinary one."""
        for _ in range(RUNS):
            amount, values = self.random_investment()
            inflation = self.random.uniform(0.1, 100)
            with self.subTest(amount=amount, inflation=inflation):
                result = calculate_returns(amount, values, inflation)
                self.assertLessEqual(result["real_annualised_return"],
                                     result["annualised_return"])
                self.assertEqual(len(values), len(result["yearly_returns"]))

    def test_size_of_investment_does_not_matter(self):
        """Expected: doubling every amount gives the same returns."""
        for _ in range(RUNS):
            amount, values = self.random_investment()
            with self.subTest(amount=amount, values=values):
                doubled = [value * 2 for value in values]
                self.assertEqual(calculate_returns(amount, values, 3),
                                 calculate_returns(amount * 2, doubled, 3))

    def test_negative_values_are_rejected(self):
        """Expected: ValueError wherever the negative value is."""
        for _ in range(RUNS):
            amount, values = self.random_investment()
            values[self.random.randrange(len(values))] = -1
            with self.subTest(amount=amount, values=values):
                with self.assertRaises(ValueError):
                    calculate_returns(amount, values, 3)


if __name__ == "__main__":
    unittest.main()
