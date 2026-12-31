"""Condition testing. Tool: unittest.

Change one property at a time to isolate the symbol and value predicates.
"""

import unittest

from investment_assistant.products import diversification_score


class TestScoreConditions(unittest.TestCase):
    def test_name_and_amount_checks(self):
        base = dict(symbol="X-1", value=5)
        for key, change, message in [
            ("symbol", b"X-1", "must be text"),
            ("symbol", "   ", "Invalid holding symbol"),
            ("value", True, "non-negative"),
            ("value", 0, "positive value"),
        ]:
            with self.subTest(key=key, change=change):
                altered = {**base, key: change}
                with self.assertRaisesRegex(ValueError, message):
                    diversification_score([altered])
        self.assertEqual(diversification_score([base])["largest_symbol"], "X-1")

    def test_majority_depends_on_value_with_the_same_symbols(self):
        for x, expected in [(5, False), (6, False), (7, True)]:
            rows = [dict(symbol="X", value=x), dict(symbol="Y", value=4),
                    dict(symbol="Z", value=2)]
            with self.subTest(x=x):
                result = diversification_score(rows)
                self.assertIs(result["concentrated"], expected)
