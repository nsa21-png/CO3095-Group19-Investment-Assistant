"""Symbolic execution. Tool: unittest.

Verify 39 bounded paths and the reported outcomes.
"""

import unittest

from investment_assistant.products import recommended_asset_mix
from tdas1.path_checks import check_tree


class TestMixPaths(unittest.TestCase):
    def test_asset_mix_symbolic_witnesses(self):
        check_tree(self, recommended_asset_mix, 39, concolic=False)
