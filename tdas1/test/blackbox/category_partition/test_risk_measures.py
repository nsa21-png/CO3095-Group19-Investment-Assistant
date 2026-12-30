"""Category partition. Tools: TSLgenerator and unittest.

Use the 32 TSLgenerator frames to combine return patterns and scale.
"""

import unittest
from pathlib import Path

from investment_assistant.products import risk_measures


class TestRiskFrames(unittest.TestCase):
    def test_generated_histories(self):
        path = Path(__file__).with_name("risk_measures.tsl")
        frames = path.read_text(encoding="utf8").split("Test Case ")[1:]
        self.assertEqual(len(frames), 32)
        errors = {
            "Text input": "100 101",
            "Empty series": [],
            "Single point": [9],
            "Invalid start": [True, 10],
            "Start at zero": [0, 10],
            "Zero before end": [4, 0, 3],
            "Invalid total": [100, -1],
            "Fractional penny": [100, 10.001],
        }
        changes = {"Rise": 10, "Flat": 0, "Fall": -10, "Complete loss": -100}
        for number, frame in enumerate(frames, 1):
            fields = dict(line.split(":", 1) for line in frame.splitlines()
                          if ":" in line)
            fields = {k.strip(): v.strip() for k, v in fields.items()}
            with self.subTest(frame=number):
                case = fields["Scenario"]
                if case != "Ordinary":
                    with self.assertRaises(ValueError):
                        risk_measures(errors[case])
                    continue
                first = changes[fields["First"]]
                second = changes[fields["Second"]]
                scale = {"Product": 1, "Portfolio": 100}[fields["Scale"]]
                mid = 100 + first
                end = mid * (100 + second) // 100
                data = [100 * scale, mid * scale, end * scale]
                result = risk_measures(data)
                # The population spread of two returns is half their gap.
                self.assertEqual(result["volatility_pct"],
                                 abs(first - second) / 2)
                self.assertEqual(result["worst_return_pct"],
                                 min(first, second))
                worst = max(0, -first, -second, 100 - end)
                self.assertEqual(result["max_drawdown_pct"], worst)
                self.assertEqual(result["down_periods"],
                                 (first < 0) + (second < 0))
