# Equivalence partitioning. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_profiles(self):
        for level, limit in [("low", 35), ("medium", 80), ("high", 135)]:
            self.assertEqual(run([("fund", 10)], level)["limit"], limit)
        for level in ["unknown", None, 2]:
            with self.assertRaises(ValueError):
                run([("fund", 10)], level)

    def test_invalid_values(self):
        for value in [-1, True, "1", float("nan"), 0.001]:
            with self.assertRaises(ValueError):
                run([("bond", value)], "low")
