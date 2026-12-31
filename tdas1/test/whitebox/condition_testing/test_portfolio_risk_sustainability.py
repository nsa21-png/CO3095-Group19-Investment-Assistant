# Condition testing. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_short_circuit_conditions(self):
        for item in [None, [], [1, 1], ["bad", 1], ["cash", -1]]:
            with self.assertRaises(ValueError):
                run([item], "low")
        self.assertTrue(run([("cash", 1)], "low")["suitable"])
        self.assertFalse(run([("stock", 1)], "low")["suitable"])
