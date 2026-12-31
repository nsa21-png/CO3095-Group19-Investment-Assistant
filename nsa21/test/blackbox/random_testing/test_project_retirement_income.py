"""NED-07 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import project_retirement_income

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return one valid value for each input."""
        retirement_age = self.random.randint(55, 75)
        return [self.random.randint(18, retirement_age - 1), retirement_age,
                round(self.random.uniform(1, 200000), 2),
                round(self.random.uniform(0, 1500), 2),
                round(self.random.uniform(-3, 7), 2),
                round(self.random.uniform(1000, 50000), 2),
                round(self.random.uniform(0, 12547.6), 2)]

    def test_savings_match_what_they_pay_for(self):
        """Expected: savings at retirement = value of everything paid out.

        Each year's payment, and what is left at 90, is taken back to its
        value at retirement by dividing by the growth since then.
        """
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = project_retirement_income(*inputs)
                growth = 1 + inputs[4] / 100
                value = 0
                for year, (age, income) in enumerate(result["incomes"]):
                    pension = inputs[6] if age >= 67 else 0
                    value += (income - pension) / growth ** year
                value += result["left"] / growth ** len(result["incomes"])
                self.assertAlmostEqual(result["pot"], value, delta=1)

    def test_income_is_the_target_until_it_is_short(self):
        """Expected: target or State Pension if higher, then below it."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = project_retirement_income(*inputs)
                short_from = result["short_from"] or 90
                for age, income in result["incomes"]:
                    pension = inputs[6] if age >= 67 else 0
                    if age < short_from:
                        self.assertEqual(max(inputs[5], pension), income)
                    elif age == short_from:
                        self.assertLess(income, inputs[5])

    def test_saving_more_never_makes_income_short_sooner(self):
        """Expected: short at the same age, later or never."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            before = project_retirement_income(*inputs)["short_from"] or 90
            inputs[3] += self.random.uniform(1, 500)
            with self.subTest(inputs=inputs):
                after = project_retirement_income(*inputs)["short_from"]
                self.assertGreaterEqual(after or 90, before)

    def test_ages_in_the_wrong_order_are_rejected(self):
        """Expected: ValueError when the age is at or past retirement."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            inputs[0] = inputs[1] + self.random.randint(0, 20)
            with self.subTest(inputs=inputs):
                self.assertRaises(
                    ValueError, project_retirement_income, *inputs)


if __name__ == "__main__":
    unittest.main()
