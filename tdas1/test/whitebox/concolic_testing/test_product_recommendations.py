"""Concolic testing. Tool: unittest.

Follow the seed path and verify each change of direction.
"""

import unittest

from investment_assistant.products import product_recommendations
from tdas1.path_checks import check_tree


class TestProductRecommendations(unittest.TestCase):
    def test_parent_flips(self):
        check_tree(self, product_recommendations, 49, concolic=True)
