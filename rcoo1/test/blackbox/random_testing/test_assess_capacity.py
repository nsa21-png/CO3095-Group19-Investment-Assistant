"""RHEMA-03 assess_capacity: random testing.

A fixed seed makes every run repeat the same inputs. Expected results come
from rules written separately in the test.

Tool: unittest.
"""

import unittest
import random
from investment_assistant.loss_capacity import assess_capacity


class AssessCapacityRandom(unittest.TestCase):

    def setUp(self):
        self.rng = random.Random(3095)

    def random_input(self):
        return {
            "annual_income": self.rng.randint(0, 120000),
            "monthly_expenses": self.rng.randint(1, 6000),
            "savings": self.rng.randint(0, 60000),
            "debt": self.rng.choice([0, self.rng.randint(1, 60000)]),
            "years": self.rng.randint(0, 60),
        }

    def test_random_low_rules(self):
        """Any one of the three warning signs must give low."""
        for _ in range(300):
            data = self.random_input()
            result = assess_capacity(**data)
            if (
                data["annual_income"] < 12 * data["monthly_expenses"]
                or data["savings"] < 3 * data["monthly_expenses"]
                or data["years"] < 5
            ):
                self.assertEqual(result["level"], "low", data)
            self.assertIn(result["points"], range(9), data)

    def test_random_more_savings_never_hurts(self):
        """Adding savings must never lower the points."""
        for _ in range(200):
            data = self.random_input()
            before = assess_capacity(**data)["points"]
            data["savings"] += self.rng.randint(1, 50000)
            self.assertGreaterEqual(
                assess_capacity(**data)["points"], before, data
            )


if __name__ == "__main__":
    unittest.main()
