# Random testing. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_seeded_allocations(self):
        import random

        rng = random.Random(26)
        for _ in range(100):
            cash, stock = (rng.randint(1, 1000), rng.randint(1, 1000))
            result = run([("cash", cash), ("stock", stock)], "medium")
            self.assertAlmostEqual(
                result["score"], 200 * stock / (cash + stock), delta=0.00501
            )
            self.assertEqual(
                result["suitable"], 200 * stock <= 80 * (cash + stock)
            )
