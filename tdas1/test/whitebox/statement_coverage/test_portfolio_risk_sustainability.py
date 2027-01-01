# Statement coverage. Tool: unittest.

import unittest
from investment_assistant.products import (
    portfolio_risk_sustainability as run,
)


class TestSuitabilityStatements(unittest.TestCase):

    def test_validation_messages(self):
        cases = [
            (None, "Supply a list or tuple"),
            ([None], "Supply asset type"),
            ([["cash"]], "Supply asset type"),
            ([[1, 10]], "Unknown asset type"),
            ([["bad", 10]], "Unknown asset type"),
            ([["cash", -1]], "Invalid holding value"),
            ([["cash", 0]], "Portfolio must have a positive value"),
        ]

        for holdings, message in cases:
            with self.subTest(holdings=holdings):
                with self.assertRaisesRegex(ValueError, message):
                    run(holdings, "low")

    def test_accumulation_and_return(self):
        holdings = [
            ("cash", 0),
            ("bond", 60),
            ("fund", 20),
            ("stock", 20),
        ]

        result = run(holdings, "medium")

        self.assertEqual(result["level"], "medium")
        self.assertEqual(result["score"], 60)
        self.assertEqual(result["limit"], 80)
        self.assertTrue(result["suitable"])
        self.assertEqual(result["status"], "within_profile")

    def test_above_profile_statement(self):
        result = run([("crypto", 100)], "low")
        self.assertEqual(result["status"], "above_profile")
        self.assertFalse(result["suitable"])
