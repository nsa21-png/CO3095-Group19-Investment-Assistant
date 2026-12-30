"""Equivalence partitioning. Tool: unittest.

Classify rule outcomes and the accepted representations of money.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import price_alerts


class TestAlertPartitions(unittest.TestCase):
    def test_pending_fired_and_equivalent_rules(self):
        data = {"M": {"price": 18.50}}
        fired = ("M", "up", Decimal("16.40"))
        same = ("M", "up", 16.4)
        other = ("M", "down", 23)
        pending = [("M", "down", 10), ("M", "up", 34)]
        result = price_alerts(data, [fired, same, other] + pending)
        self.assertEqual(result, [fired, other])
        self.assertIsInstance(result[0][2], Decimal)

    def test_unsupported_product_direction_or_amount(self):
        data = {"M": {"price": 12}, "Z": {"price": float("nan")}}
        for rule in [("X", "up", 2), ("M", "fall", 2), ("M", "up", "2"),
                     ("M", "up", 5.555), ("Z", "down", 12)]:
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                price_alerts(data, [rule])
