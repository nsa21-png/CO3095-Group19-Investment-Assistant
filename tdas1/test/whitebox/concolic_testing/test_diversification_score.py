"""Concolic testing. Tool: unittest.

Replay the seed and check each new path up to its changed decision.
"""

import unittest

from investment_assistant.products import diversification_score
from tdas1.path_checks import check_tree


class TestDiversificationScore(unittest.TestCase):
    def test_parent_flips(self):
        check_tree(self, diversification_score, 20, concolic=True)
