"""Symbolic execution. Tool: unittest.

Check the 20 path conditions with up to two holdings.
"""

import unittest

from investment_assistant.products import diversification_score
from tdas1.path_checks import check_tree


class TestDiversificationScore(unittest.TestCase):
    def test_symbolic_witnesses(self):
        check_tree(self, diversification_score, 20, concolic=False)
