"""Category partition. Tools: TSLgenerator and unittest.

Combine the symbol relationship, amount split and container in 32 frames.
"""

import unittest
from pathlib import Path

from investment_assistant.products import diversification_score


class TestScoreFrames(unittest.TestCase):
    def test_generated_combinations(self):
        path = Path(__file__).with_name("diversification_score.tsl")
        frames = path.read_text(encoding="utf8").split("Test Case ")[1:]
        self.assertEqual(len(frames), 32)
        errors = {
            "Wrong container": "A 20",
            "No holdings": [],
            "Nonrecord": ["ABC"],
            "Missing symbol": [dict(value=30)],
            "Bad symbol": [dict(symbol="A!", value=20)],
            "Missing value": [dict(symbol="ABC")],
            "Negative amount": [dict(symbol="A", value=-3)],
            "Zero total": [dict(symbol="A", value=0)],
        }
        # Amounts, score for distinct symbols, and largest share.
        splits = {
            "Equal": (20, 20, 50, 50),
            "First larger": (80, 20, 32, 80),
            "Second larger": (10, 30, 37.5, 75),
            "Second zero": (20, 0, 0, 100),
        }
        names = {"Same": "A", "Same after cleanup": " a ", "Distinct": "B"}
        for num, frame in enumerate(frames, 1):
            fields = dict(line.split(":", 1) for line in frame.splitlines()
                          if ":" in line)
            fields = {k.strip(): v.strip() for k, v in fields.items()}
            with self.subTest(frame=num):
                case = fields["Input"]
                if case != "Valid":
                    with self.assertRaises(ValueError):
                        diversification_score(errors[case])
                    continue
                first, second, score, share = splits[fields["Amounts"]]
                other = names[fields["Symbols"]]
                rows = [dict(symbol="A", value=first),
                        dict(symbol=other, value=second)]
                if fields["Container"] == "Tuple":
                    rows = tuple(rows)
                if other != "B":
                    score, share = 0, 100
                result = diversification_score(rows)
                self.assertEqual(result["score"], score)
                self.assertEqual(result["largest_pct"], share)
                self.assertIs(result["concentrated"], share > 50)
