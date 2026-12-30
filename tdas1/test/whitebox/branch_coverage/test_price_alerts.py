"""Branch coverage. Tool: unittest.

Pair hit/miss branches and first/repeated decisions for both directions.
"""

import unittest

from investment_assistant.products import price_alerts as run


class TestAlertBranches(unittest.TestCase):
    def test_price_relative_to_target(self):
        up = ("A", "up", 15)
        down = ("A", "down", 15)
        for quote, expected in [(14, [down]), (15, [up, down]), (16, [up])]:
            with self.subTest(price=quote):
                data = {"A": {"price": quote}}
                self.assertEqual(run(data, [up, down, up, down]), expected)

    def test_rule_rejections_and_empty_input(self):
        data = {"A": {"price": 15}, "Z": {"price": False}}
        self.assertEqual(run(data, []), [])
        rules = [
            ("Z", "up", 10), ("A", "up", -0.01), ("A", "down", 2.345),
            ("X", "up", 15), ("A", "either", 8),
        ]
        for rule in rules:
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                run(data, [rule])
