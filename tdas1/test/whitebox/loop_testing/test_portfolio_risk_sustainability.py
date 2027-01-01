# Loop testing. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_iterations(self):
        with self.assertRaises(ValueError):
            run([], "low")
        for count in [1, 2, 50]:
            self.assertEqual(run([("fund", 1)] * count, "high")["score"], 100)
        self.assertEqual(
            run([("cash", 0), ("bond", 1), ("stock", 1)], "high")["score"], 100
        )
        with self.assertRaises(ValueError):
            run([("cash", 1), ("bad", 1)], "low")
