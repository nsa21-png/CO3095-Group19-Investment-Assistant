"""Statement coverage. Tool: unittest.

Walk the two continue statements, accumulation and all four raises.
"""

import unittest

from investment_assistant.products import price_alerts


class TestAlertStatements(unittest.TestCase):
    def test_collect_matching_rules_in_order(self):
        rows = {"FT": {"price": 3.75}, "BK": {"price": 9}}
        rules = [("FT", "up", 4), ("BK", "down", 8), ("FT", "down", 4),
                 ("BK", "up", 8)]
        self.assertEqual(price_alerts(rows, rules + [rules[2]]),
                         rules[2:])

    def test_error_sites(self):
        rows = {"OK": {"price": 5}, "BAD": {"price": -1}}
        examples = [
            (("MISSING", "up", 1), "Unknown product"),
            (("OK", "higher", 2), "Invalid direction"),
            (("OK", "down", None), "Invalid target"),
            (("OK", "up", 1.011), "Invalid target"),
            (("BAD", "up", 3), "Invalid price"),
        ]
        for rule, message in examples:
            with self.subTest(rule=rule):
                with self.assertRaisesRegex(ValueError, message):
                    price_alerts(rows, [rule])
