"""Loop testing. Tool: unittest.

Vary observations and actual return periods separately.
"""

import unittest

from investment_assistant.products import risk_measures


class TestRiskLoop(unittest.TestCase):
    def test_history_lengths(self):
        # Two, three and eleven observations yield one, two and ten periods.
        for size in (0, 1, 2, 3, 4, 10, 11):
            data = [100 - i for i in range(size)]
            with self.subTest(size=size):
                if size < 2:
                    with self.assertRaises(ValueError):
                        risk_measures(data)
                else:
                    report = risk_measures(data)
                    self.assertEqual(report["periods"], size - 1)
                    self.assertEqual(report["down_periods"], size - 1)
                    self.assertEqual(report["max_drawdown_pct"], size - 1)

    def test_recoveries_and_exits(self):
        data = [10, 12, 6, 10, 8, 13, 14, 8, 9, 10]
        self.assertEqual(risk_measures(data)["max_drawdown_pct"], 50)
        for index, value in [(0, False), (1, -1), (3, 0), (9, 0.002)]:
            sample = data.copy()
            sample[index] = value
            with self.subTest(index=index), self.assertRaises(ValueError):
                risk_measures(sample)
