"""Category partition. Tools: TSLgenerator and unittest.

Exercise each frame from the product recommendations specification.
"""

import unittest
from pathlib import Path

from investment_assistant.products import product_recommendations as choose


class TestOfferFrames(unittest.TestCase):
    def test_generated_frames(self):
        path = Path(__file__).with_name("product_recommendations.tsl")
        frames = path.read_text(encoding="utf8").split("Test Case ")[1:]
        self.assertEqual(len(frames), 38)
        valid = {"pence": dict(bond=50, fund=20, share=30)}
        errors = {
            "Wrong catalogue type": ((), valid),
            "Missing mix": ({}, None),
            "Missing pence": ({}, {}),
            "Extra category": ({}, {"pence": dict(valid["pence"], cash=1)}),
            "Fractional penny budget": (
                {}, {"pence": dict(valid["pence"], bond=0.5)}),
            "Negative budget": ({}, {"pence": dict(valid["pence"], fund=-2)}),
            "Empty allocation": ({}, {"pence": dict.fromkeys(valid["pence"],
                                                             0)}),
            "Invalid code type": ({1: {}}, valid),
            "Blank code": ({" ": {}}, valid),
            "Missing record": ({"A": None}, valid),
            "Invalid price": ({"A": dict(kind="fund", price=1.001)}, valid),
        }
        for number, frame in enumerate(frames, 1):
            fields = dict(line.split(":", 1) for line in frame.splitlines()
                          if ":" in line)
            fields = {k.strip(): v.strip() for k, v in fields.items()}
            with self.subTest(frame=number):
                case = fields["Scenario"]
                if case != "Ordinary":
                    with self.assertRaises(ValueError):
                        choose(*errors[case])
                    continue
                kind = fields["Category"].lower()
                limit = {"No allocation": 0, "One pound": 100,
                         "Three pounds": 300}[fields["Budget"]]
                mix = {"pence": dict.fromkeys(valid["pence"], 1)}
                mix["pence"][kind] = limit
                offers = {
                    "Missing": {},
                    "Unpriced": {"Z": dict(kind=kind, price=0)},
                    "Two options": {"A": dict(kind=kind, price=0.60),
                                    "B": dict(kind=kind, price=0.85)},
                }
                offer = fields["Offer"]
                expected = None, 0, limit
                if offer == "Two options" and limit:
                    expected = {100: ("B", 1, 15), 300: ("A", 5, 0)}[limit]
                item = choose(offers[offer], mix)[kind]
                self.assertEqual((item["code"], item["units"],
                                  item["left_pence"]), expected)
