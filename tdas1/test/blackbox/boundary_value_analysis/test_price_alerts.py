"""Boundary value analysis. Tool: unittest.

Probe a penny below, exactly on and a penny above the trigger.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import price_alerts


class TestAlertBoundaries(unittest.TestCase):
    def test_crossing_999_pence(self):
        up = ("P", "up", 9.99)
        down = ("P", "down", Decimal("9.99"))
        for pence, hits in [(998, [down]), (999, [up, down]), (1000, [up])]:
            with self.subTest(pence=pence):
                price = Decimal(pence) / 100
                result = price_alerts({"P": {"price": price}}, [up, down])
                self.assertEqual(result, hits)

    def test_smallest_valid_target_and_precision(self):
        rows = {"P": {"price": 0}}
        rule = ("P", "up", 0)
        self.assertEqual(price_alerts(rows, [rule]), [rule])
        self.assertFalse(price_alerts(rows, [("P", "up", 0.01)]))
        for target in (-0.01, 0.001):
            with self.subTest(target=target), self.assertRaises(ValueError):
                price_alerts(rows, [("P", "down", target)])
