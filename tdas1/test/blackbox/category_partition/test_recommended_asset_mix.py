"""Category partition. Tools: TSLgenerator and unittest.

Run the 8 error and 18 ordinary TSLgenerator frames.
"""

import unittest
from pathlib import Path

from investment_assistant.products import recommended_asset_mix


class TestMixFrames(unittest.TestCase):
    def test_generated_frames(self):
        path = Path(__file__).with_name("recommended_asset_mix.tsl")
        frames = path.read_text(encoding="utf8").split("Test Case ")[1:]
        self.assertEqual(len(frames), 26)
        errors = {
            "Missing level": ({}, 1),
            "Inconsistent profile": ({"level": "low", "consistent": False}, 1),
            "Unknown level": ("unrated", 1),
            "Budget as text": ("low", "50"),
            "Negative deposit": ("high", [-1]),
            "Zero deposit": ("low", [0]),
            "Fractional penny": ("medium", [0.001]),
            "Boolean deposit": ("low", [True]),
        }
        pounds = {"low": (70, 25, 5), "medium": (40, 40, 20),
                  "high": (15, 35, 50)}
        tiny = {"low": (1, 1, 0), "medium": (1, 1, 0), "high": (0, 1, 1)}
        for number, frame in enumerate(frames, 1):
            fields = dict(line.strip().split(":", 1)
                          for line in frame.splitlines() if ":" in line)
            fields = {k.strip(): v.strip() for k, v in fields.items()}
            case = fields["Scenario"]
            with self.subTest(frame=number, scenario=case):
                if case != "Ordinary":
                    with self.assertRaises(ValueError):
                        recommended_asset_mix(*errors[case])
                    continue
                level = fields["Level"].lower()
                profiles = {"Plain level": level,
                            "Profile dictionary": {"level": level}}
                budgets = {
                    "Percentages only": ([], (0, 0, 0)),
                    "One pound": (1, pounds[level]),
                    "Two deposits totalling two pence": ([0.01, 0.01],
                                                         tiny[level]),
                }
                budget, expected = budgets[fields["Budget"]]
                result = recommended_asset_mix(profiles[fields["Source"]],
                                               budget)
                kinds = ("bond", "fund", "share")
                self.assertEqual(result["percentages"],
                                 dict(zip(kinds, pounds[level])))
                self.assertEqual(result["pence"], dict(zip(kinds, expected)))
