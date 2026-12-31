"""NED-05 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return 1 to 20 random valid sales and a random income."""
        sales = [(round(self.random.uniform(0, 20000), 2),
                  round(self.random.uniform(0, 15000), 2))
                 for _ in range(self.random.randint(1, 20))]
        return sales, round(self.random.uniform(0, 60000), 2)

    def test_tax_matches_a_second_method(self):
        """Expected: 18% of the taxable gain plus 6% of what is over.

        The 24% rate is 18% plus an extra 6%, paid only on the part that
        takes income and gains above 37700.
        """
        for _ in range(RUNS):
            sales, income = self.random_inputs()
            with self.subTest(sales=sales, income=income):
                net_gain = sum(sale[0] for sale in sales) - sum(
                    sale[1] for sale in sales)
                taxable = max(0, net_gain - 3000)
                over = min(taxable, max(0, income + taxable - 37700))
                result = estimate_capital_gains_tax(sales, income)
                self.assertAlmostEqual(
                    taxable * 0.18 + over * 0.06, result["tax"], delta=0.011)

    def test_order_of_sales_does_not_matter(self):
        """Expected: the same result when the sales are reversed."""
        for _ in range(RUNS):
            sales, income = self.random_inputs()
            with self.subTest(sales=sales, income=income):
                self.assertEqual(
                    estimate_capital_gains_tax(sales, income),
                    estimate_capital_gains_tax(sales[::-1], income))

    def test_more_income_never_lowers_the_tax(self):
        """Expected: tax stays the same or goes up with income."""
        for _ in range(RUNS):
            sales, income = self.random_inputs()
            extra = round(self.random.uniform(0, 20000), 2)
            with self.subTest(sales=sales, income=income, extra=extra):
                self.assertLessEqual(
                    estimate_capital_gains_tax(sales, income)["tax"],
                    estimate_capital_gains_tax(sales, income + extra)["tax"])

    def test_negative_amounts_are_rejected(self):
        """Expected: ValueError for one random amount below 0."""
        for _ in range(RUNS):
            sales, income = self.random_inputs()
            bad = [100, 100]
            bad[self.random.randrange(2)] = -self.random.uniform(0.01, 5000)
            with self.subTest(bad=bad):
                self.assertRaises(
                    ValueError, estimate_capital_gains_tax,
                    sales[:19] + [tuple(bad)], income)


if __name__ == "__main__":
    unittest.main()
