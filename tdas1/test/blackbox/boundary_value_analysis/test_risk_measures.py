"""Boundary value analysis. Tool: unittest.

Test the minimum history length, the penny limit and a complete loss.
"""

import unittest
from decimal import Decimal

from investment_assistant.products import risk_measures


class TestHistoryLimits(unittest.TestCase):
    def test_number_of_observations(self):
        for data in ([], [10]):
            with self.assertRaises(ValueError):
                risk_measures(data)
        self.assertEqual(risk_measures([10, 11])["periods"], 1)
        self.assertEqual(risk_measures([10, 11, 12])["periods"], 2)

    def test_first_price_must_be_positive(self):
        for start in (-0.01, 0, Decimal("0.009")):
            with self.subTest(start=start), self.assertRaises(ValueError):
                risk_measures([start, 0.01])
        result = risk_measures([0.01, Decimal("0.020")])
        self.assertEqual(result["worst_return_pct"], 100)

    def test_zero_can_only_end_a_series(self):
        for last in (-0.01, 0.001):
            with self.subTest(last=last), self.assertRaises(ValueError):
                risk_measures([1, last])
        self.assertEqual(risk_measures([1, 0])["max_drawdown_pct"], 100)
        self.assertEqual(risk_measures([1, 0.01])["max_drawdown_pct"], 99)
        with self.assertRaises(ValueError):
            risk_measures([1, 0, 0.01])

    def test_round_only_the_final_percentages(self):
        # The exact loss is 1.015%. A float conversion before rounding
        # would make this slightly smaller than the halfway point.
        report = risk_measures([200, Decimal("197.97")])
        self.assertEqual(report["max_drawdown_pct"], 1.02)
        self.assertEqual(report["worst_return_pct"], -1.02)

    def test_excessive_percentage(self):
        with self.assertRaisesRegex(ValueError, "too large"):
            risk_measures([Decimal("0.01"), 10**28])
