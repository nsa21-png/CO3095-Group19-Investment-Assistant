# Branch coverage. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_invalid(self):
        for holdings in [
            None,
            [None],
            [("cash",)],
            [(1, 10)],
            [("bad", 10)],
            [("cash", -1)],
            [],
            [("cash", 0)],
        ]:
            with self.subTest(holdings=holdings), self.assertRaises(
                ValueError
            ):
                run(holdings, "low")

    def test_valid(self):
        self.assertEqual(
            run([("cash", 0), ("fund", 35), ("bond", 65)], "low"),
            dict(
                level="low",
                score=35,
                limit=35,
                suitable=True,
                status="within_profile",
            ),
        )
        self.assertEqual(
            run([("crypto", 10)], "low"),
            dict(
                level="low",
                score=300,
                limit=35,
                suitable=False,
                status="above_profile",
            ),
        )
        self.assertEqual(
            run([("stock", 10), ("cash", 30)], "medium")["score"], 50
        )
