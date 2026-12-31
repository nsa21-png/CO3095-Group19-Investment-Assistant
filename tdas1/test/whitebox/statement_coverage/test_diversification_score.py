"""Statement coverage. Tool: unittest.

Execute each error message and follow a mixed portfolio to the return.
"""

import unittest
from copy import deepcopy

from investment_assistant.products import diversification_score


class TestScoreStatements(unittest.TestCase):
    def test_messages(self):
        cases = [
            (7, "list or tuple"),
            ((), "Add a holding"),
            ([None], "symbol and a value"),
            ([{}], "symbol must be text"),
            ([{"symbol": "A B"}], "Invalid holding symbol"),
            ([{"symbol": "B"}], "non-negative"),
            ([dict(symbol="C", value=0)], "positive value"),
        ]
        for data, message in cases:
            with self.subTest(data=data):
                with self.assertRaisesRegex(ValueError, message):
                    diversification_score(data)

    def test_accumulation_and_summary(self):
        holdings = [dict(symbol=" gb ", value=40),
                    dict(symbol="old", value=0),
                    dict(symbol="A", value=35),
                    dict(symbol="B", value=25)]
        original = deepcopy(holdings)
        self.assertEqual(diversification_score(holdings), {
            "score": 65.5, "symbols": 3, "largest_symbol": "GB",
            "largest_pct": 40, "concentrated": False,
        })
        self.assertEqual(holdings, original)
