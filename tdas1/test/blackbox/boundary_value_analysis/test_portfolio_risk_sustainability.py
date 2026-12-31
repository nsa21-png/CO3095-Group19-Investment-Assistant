# Boundary value analysis. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_limit(self):
        for stock, expected in [(17.49, True), (17.5, True), (17.51, False)]:
            with self.subTest(stock=stock):
                self.assertEqual(
                    run(
                        [("stock", stock), ("cash", round(100 - stock, 2))],
                        "low",
                    )["suitable"],
                    expected,
                )

    def test_zero(self):
        with self.assertRaises(ValueError):
            run([("cash", 0)], "low")
        self.assertTrue(run([("cash", 0.01)], "low")["suitable"])
