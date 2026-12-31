"""Condition testing. Tool: unittest.

Vary one condition at a time while fixing the price or the target.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import price_alerts


class TestAlertConditions(unittest.TestCase):
    def test_side_of_target_and_seen_flag(self):
        rows = {"R": {"price": 6}}
        for side, level, fires in [("up", 5, True), ("up", 7, False),
                                   ("down", 5, False), ("down", 7, True)]:
            with self.subTest(side=side, level=level):
                rule = ("R", side, level)
                hits = price_alerts(rows, [rule, rule])
                self.assertEqual(hits, [rule] if fires else [])

    def test_finite_sign_and_fraction_terms(self):
        # A non-finite value short-circuits the sign comparison. For a
        # third decimal place, only a non-zero digit invalidates the price.
        for value in (Decimal("NaN"), -7, Decimal("7.001"), True):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "Invalid target"):
                    price_alerts({"A": {"price": 7}}, [("A", "up", value)])
                with self.assertRaisesRegex(ValueError, "Invalid price"):
                    price_alerts({"A": {"price": value}}, [("A", "up", 7)])
        rule = ("A", "up", Decimal("7.000"))
        self.assertEqual(price_alerts({"A": {"price": 7}}, [rule]), [rule])
