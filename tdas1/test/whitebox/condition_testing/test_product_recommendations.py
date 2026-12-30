"""Condition testing. Tool: unittest.

Vary the type and contents of budgets and codes independently.
"""

import unittest

from investment_assistant.products import product_recommendations as choose
from tdas1.path_checks import _traced


class TestOfferConditions(unittest.TestCase):
    def test_operands_evaluated(self):
        valid = dict(bond=2, fund=0, share=1)
        for budgets, code, tokens in [
            ([], "X", ["C+"]),
            ({"fund": 3}, "X", ["C-", "D+"]),
            (valid, 1, ["C-", "D-", "I+"]),
            (valid, " ", ["C-", "D-", "I-", "J+"]),
            (valid, "X", ["C-", "D-", "I-", "J-"]),
        ]:
            events = []
            mix = {"pence": budgets}
            data = {code: dict(kind="bond", price=0.01)}
            with self.subTest(tokens=tokens):
                for call in (choose, _traced(choose, events)):
                    if tokens[-1] == "J-":
                        self.assertEqual(call(data, mix)["bond"]["units"], 2)
                    else:
                        with self.assertRaises(ValueError):
                            call(data, mix)
                self.assertEqual([tag for tag in events if tag[0] in "CDIJ"],
                                 tokens)

    def test_independent_price_and_budget_guards(self):
        for value in (True, -1, 0):
            limits = dict(fund=value, bond=0, share=0)
            with self.subTest(value=value), self.assertRaises(ValueError):
                choose({}, {"pence": limits})
        mix = {"pence": dict(bond=100, fund=100, share=0)}
        for price in (False, -2, 0.003):
            with self.subTest(price=price), self.assertRaises(ValueError):
                choose({"X": dict(kind="bond", price=price)}, mix)
        for price, code in [(0, None), (1, "X"), (1.01, None)]:
            data = {"X": dict(kind="bond", price=price)}
            self.assertEqual(choose(data, mix)["bond"]["code"], code)
