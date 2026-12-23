"""NED-02 black-box tests: random testing.

Tool: unittest with Python's random module. Inputs are generated within a
constrained range, as taught in Lecture 8, from a fixed seed. The tests
check properties that must hold for every input.
"""

import random
import unittest

from investment_assistant.calculators import fee_impact

SEED = 3095
RUNS = 200


class TestRandom(unittest.TestCase):
    """Property checks on randomly generated inputs."""

    def setUp(self):
        """Start every test from the same seed."""
        self.random = random.Random(SEED)

    def random_inputs(self):
        """Return random valid growth inputs and two fees."""
        return (
            round(self.random.uniform(100, 100000), 2),
            round(self.random.uniform(0, 2000), 2),
            round(self.random.uniform(-20, 20), 2),
            self.random.randint(1, 60),
            round(self.random.uniform(0, 10), 2),
            round(self.random.uniform(0, 10), 2),
        )

    def test_fees_never_increase_the_value(self):
        """Expected: the value with a fee is never above the one without."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = fee_impact(*inputs)
                self.assertLessEqual(
                    result["value_with_fee"], result["value_without_fees"])
                self.assertGreaterEqual(result["fee_cost"], 0)

    def test_cheaper_option_is_worth_more(self):
        """Expected: the cheaper option never ends with a lower value."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = fee_impact(*inputs)
                gap = (result["value_with_other_fee"]
                       - result["value_with_fee"])
                self.assertAlmostEqual(abs(gap), result["saving"], places=2)
                if result["cheaper_option"] == "other":
                    self.assertGreaterEqual(gap, 0)
                else:
                    self.assertLessEqual(gap, 0)

    def test_one_cost_for_each_year(self):
        """Expected: one cost per year, ending at the total fee cost."""
        for _ in range(RUNS):
            inputs = self.random_inputs()
            with self.subTest(inputs=inputs):
                result = fee_impact(*inputs)
                self.assertEqual(inputs[3], len(result["yearly_costs"]))
                self.assertEqual(
                    result["fee_cost"], result["yearly_costs"][-1])

    def test_invalid_fees_are_rejected(self):
        """Expected: ValueError for fees above 10 or below 0."""
        for _ in range(RUNS):
            fee = self.random.uniform(10.01, 100)
            with self.subTest(fee=fee):
                self.assertRaises(
                    ValueError, fee_impact, 1000, 0, 5, 1, fee, 1)
                self.assertRaises(
                    ValueError, fee_impact, 1000, 0, 5, 1, 1, -fee)


if __name__ == "__main__":
    unittest.main()
