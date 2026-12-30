"""Branch coverage. Tool: unittest.

Check both outcomes of each guard and each running comparison.
"""

import unittest

from investment_assistant.products import risk_measures as run


class TestRiskBranches(unittest.TestCase):
    def test_reject_invalid_series(self):
        for seq in ("10 11", [2], [None, 3], [0, 20], [10, 0, 1],
                    [10, False], [10, -5], [10, 0.007],
                    [0.01, 10**28, 0.01]):
            with self.subTest(seq=seq), self.assertRaises(ValueError):
                run(seq)

    def test_new_peak_decline_smaller_reversal_and_flat(self):
        # Changes are +20%, -25%, +10%, 0% and -10%. The earlier 25%
        # decline remains the largest until the last value reaches 89.10.
        actual = run([100, 120, 90, 99, 99, 89.10])
        self.assertEqual(actual, {
            "periods": 5, "down_periods": 2, "volatility_pct": 15.62,
            "worst_return_pct": -25, "max_drawdown_pct": 25.75,
        })

    def test_final_loss_and_single_gain(self):
        loss = run([100, 0])
        self.assertEqual(loss["max_drawdown_pct"], 100)
        self.assertEqual(loss["worst_return_pct"], -100)
        self.assertEqual(loss["volatility_pct"], 0)
        gain = run([25, 30])
        self.assertEqual(gain["worst_return_pct"], 20)
        self.assertEqual(gain["down_periods"], 0)
        self.assertEqual(gain["max_drawdown_pct"], 0)
