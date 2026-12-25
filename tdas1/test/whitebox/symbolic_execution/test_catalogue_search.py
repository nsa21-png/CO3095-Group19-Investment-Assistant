"""Symbolic execution with empty text, unrestricted kind and valid integer
bounds L,H follows the inclusion path iff 0 ≤ L ≤ H and L ≤ p ≤ H.
For F at 99 choose L=H=99. S at 100 fails the upper guard and B at 0
fails the lower guard. Only F survives (test_symbolic).
"""

import unittest

from investment_assistant.products import catalogue_search as run

DATA = {
    "F": {"name": "Growth", "kind": "fund", "price": 99},
    "S": {"name": "Acme", "kind": "share", "price": 100},
    "B": {"name": "Gilts", "kind": "bond", "price": 0},
}


class TestProducts(unittest.TestCase):

    def test_symbolic(self):
        args = ("", None, 99, 99)
        self.assertEqual("".join(run(DATA, *args)), "F")
