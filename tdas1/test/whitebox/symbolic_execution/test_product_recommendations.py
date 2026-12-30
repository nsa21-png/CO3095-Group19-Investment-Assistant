"""Symbolic execution. Tool: unittest.

Verify each input against the bounded decision tree.
"""

import unittest

from investment_assistant.products import product_recommendations
from tdas1.path_checks import check_tree


class TestProductRecommendations(unittest.TestCase):
    def test_symbolic_witnesses(self):
        check_tree(self, product_recommendations, 49, concolic=False)
