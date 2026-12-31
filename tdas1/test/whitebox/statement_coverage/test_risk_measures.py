"""Statement coverage. Tool: unittest.

Execute each running update and all error statements.
"""

import unittest

from investment_assistant.products import risk_measures


class TestRiskStatements(unittest.TestCase):
    def test_updates_and_result_fields(self):
        data = [80, 100, 75]
        report = risk_measures(data)
        self.assertEqual(report, dict(periods=2, down_periods=1,
                                      volatility_pct=25, worst_return_pct=-25,
                                      max_drawdown_pct=25))
        self.assertEqual(data, [80, 100, 75])

    def test_validation_messages(self):
        for values, phrase in [
            ({}, "list or tuple"), ([], "At least two"),
            ([-5, 1], "Start"), ([4, 0, 9], "last value"),
            ([1, 10**30], "too large"),
            ([8, 1.234], "Invalid price"), ([8, None], "Invalid price"),
        ]:
            with self.subTest(values=values):
                with self.assertRaisesRegex(ValueError, phrase):
                    risk_measures(values)
