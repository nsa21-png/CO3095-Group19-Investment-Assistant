"""Loop testing. Tool: unittest.

Check catalogue lengths and the position of the winning quote.
"""

import unittest

from investment_assistant.products import product_recommendations as choose


class TestOfferLoop(unittest.TestCase):
    def test_winner_at_any_position(self):
        mix = {"pence": dict(bond=0, fund=100, share=0)}
        for size in (0, 1, 2, 3, 10):
            for index in range(max(1, size)):
                data = {str(i): dict(kind="fund", price=0.90)
                        for i in range(size)}
                if size:
                    data[str(index)]["price"] = 0.50
                with self.subTest(size=size, index=index):
                    pick = choose(data, mix)["fund"]
                    expected = str(index) if size else None
                    self.assertEqual(pick["code"], expected)
                    self.assertEqual(pick["units"], 2 if size else 0)

    def test_skips_and_late_failure(self):
        mix = {"pence": dict(fund=100, share=500, bond=20)}
        data = {str(i): dict(kind="share", price=price)
                for i, price in enumerate([1, 0, 6, 2, 0, 8, 3, 4, 5, 6])}
        data["2"] = {"kind": "cash"}
        self.assertEqual(choose(data, mix)["share"]["code"], "0")
        for value in (False, -2, 0.001):
            data["9"]["price"] = value
            with self.subTest(last=value), self.assertRaises(ValueError):
                choose(data, mix)
