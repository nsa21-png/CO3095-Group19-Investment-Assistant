"""Boundary value analysis. Tool: unittest.

Check monetary precision, the minimum and rounding ties.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import recommended_asset_mix as split


class TestBudgetBoundaries(unittest.TestCase):
    def test_minimum_positive_budget(self):
        for value in (-0.01, 0, Decimal("0.009")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                split("low", value)
        tiny = split("low", Decimal("0.010"))
        self.assertEqual(tiny["pence"], {"bond": 1, "fund": 0, "share": 0})

    def test_both_sides_of_an_exact_split(self):
        profile = {"level": "medium"}
        for amount, expected in [
                (0.99, {"bond": 40, "fund": 39, "share": 20}),
                (1.00, {"bond": 40, "fund": 40, "share": 20}),
                (1.01, {"bond": 41, "fund": 40, "share": 20})]:
            with self.subTest(amount=amount):
                self.assertEqual(split(profile, [amount])["pence"], expected)

    def test_pennies_beyond_float_precision(self):
        amount = Decimal("90071992547409.93")
        self.assertEqual(sum(split("high", amount)["pence"].values()),
                         9007199254740993)
