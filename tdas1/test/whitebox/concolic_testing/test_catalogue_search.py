"""Concolic walk in test_concolic starts at L=0,H=99. F passes, S takes
100 > H, B passes. Preserve H ≥ 99 and negate S's comparison to H ≥ 100.
Choose 100 and rerun. FB becomes FSB.
"""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_concolic(self):
        args = ("", None, 0, 99)
        self.assertEqual("".join(run(DATA, *args)), "FB")
        args = ("", None, 0, 100)
        self.assertEqual("".join(run(DATA, *args)), "FSB")
