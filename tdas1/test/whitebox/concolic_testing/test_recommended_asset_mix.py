"""Concolic testing. Tool: unittest.

Start with one concrete path and verify 38 prefix flips.
"""

import unittest

from investment_assistant.products import recommended_asset_mix
from tdas1.path_checks import check_tree


class TestMixFlips(unittest.TestCase):
    def test_asset_mix_parent_flips(self):
        check_tree(self, recommended_asset_mix, 39, concolic=True)
