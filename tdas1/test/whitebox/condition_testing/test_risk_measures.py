"""Condition testing. Tool: unittest.

Check individual currency conditions and independent peak decisions.
"""

import unittest

from investment_assistant.products import risk_measures
from tdas1.path_checks import _traced


class TestRiskConditions(unittest.TestCase):
    def test_first_value_operands(self):
        for value, expected in [(None, ["C+"]), (-1, ["C+"]),
                                (0.003, ["C+"]), (0, ["C-", "D+"]),
                                (1, ["C-", "D-"])]:
            seen = []
            with self.subTest(value=value):
                for call in (risk_measures, _traced(risk_measures, seen)):
                    if value == 1:
                        self.assertEqual(call([value, 1])["down_periods"], 0)
                    else:
                        with self.assertRaises(ValueError):
                            call([value, 1])
                self.assertEqual([v for v in seen if v[0] in "CD"], expected)

    def test_loss_is_independent_of_drawdown_record(self):
        # The move from 90 to 85 is a loss without a new drawdown record.
        data = [100, 80, 90, 85, 110]
        seen = []
        traced = _traced(risk_measures, seen)
        self.assertEqual(traced(data), risk_measures(data))
        self.assertEqual([v for v in seen if v[0] in "HIJ"], [
            "H+", "I-", "J+", "H-", "I-", "J-",
            "H+", "I-", "J-", "H-", "I+", "J-",
        ])
        self.assertEqual(risk_measures(data)["max_drawdown_pct"], 20)

    def test_zero_previous_price_prevents_next_quote_check(self):
        # Only the middle observation changes. With zero the denominator
        # check fires before the function looks at the final bad quote.
        for middle, expected in [(0, ["F+"]), (1, ["F-", "G+"])]:
            with self.subTest(middle=middle):
                events = []
                for measure in (risk_measures, _traced(risk_measures, events)):
                    with self.assertRaises(ValueError):
                        measure([1, middle, None])
                checks = [tag for tag in events if tag[0] in "FG"]
                self.assertEqual(checks, ["F-", "G-"] + expected)
