"""NED-06 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import estimate_dividend_tax

SEED = 3095
RUNS = 200


def tax_up_to(amount):
    """Return the tax if taxable income up to amount were all dividends."""
    return (amount * 0.1075 + max(0, amount - 37700) * 0.25
            + max(0, amount - 125140) * 0.036)


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return 1 to 50 random dividends and a random other income."""
        dividends = [round(self.random.uniform(0, 4000), 2)
                     for _ in range(self.random.randint(1, 50))]
        return dividends, round(self.random.uniform(0, 150000), 2)

    def test_tax_matches_a_second_method(self):
        """Expected: tax up to the top of the income, less the part below.

        Each higher rate is the rate before it plus 25% or 3.6% more.
        """
        for _ in range(RUNS):
            dividends, income = self.random_inputs()
            with self.subTest(dividends=dividends, income=income):
                result = estimate_dividend_tax(dividends, income)
                allowance = result["personal_allowance"]
                top = max(0, income + sum(dividends) - allowance)
                start = min(top, max(0, income - allowance) + 500)
                self.assertAlmostEqual(tax_up_to(top) - tax_up_to(start),
                                       result["tax"], delta=0.011)

    def test_every_pound_is_counted_once(self):
        """Expected: covered, untaxed and taxed parts add up to the total."""
        for _ in range(RUNS):
            dividends, income = self.random_inputs()
            with self.subTest(dividends=dividends, income=income):
                result = estimate_dividend_tax(dividends, income)
                parts = sum(amount for _, amount in result["taxed"])
                self.assertAlmostEqual(
                    result["total"],
                    result["covered"] + result["untaxed"] + parts, places=2)

    def test_more_income_never_lowers_the_tax(self):
        """Expected: tax stays the same or goes up with other income."""
        for _ in range(RUNS):
            dividends, income = self.random_inputs()
            extra = round(self.random.uniform(0, 50000), 2)
            with self.subTest(dividends=dividends, income=income):
                self.assertLessEqual(
                    estimate_dividend_tax(dividends, income)["tax"],
                    estimate_dividend_tax(dividends, income + extra)["tax"])

    def test_negative_dividends_are_rejected(self):
        """Expected: ValueError for one random dividend below 0."""
        for _ in range(RUNS):
            dividends, income = self.random_inputs()
            position = self.random.randrange(len(dividends))
            dividends[position] = -self.random.uniform(0.01, 4000)
            with self.subTest(position=position):
                self.assertRaises(
                    ValueError, estimate_dividend_tax, dividends, income)


if __name__ == "__main__":
    unittest.main()
