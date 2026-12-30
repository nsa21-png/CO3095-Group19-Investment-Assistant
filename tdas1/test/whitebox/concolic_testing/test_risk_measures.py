"""Concolic testing. Tool: unittest.

Follow the seed path and verify each change of direction.
"""

import unittest

from investment_assistant.products import risk_measures
from tdas1.path_checks import check_tree


class TestRiskMeasures(unittest.TestCase):
    def test_parent_flips(self):
        check_tree(self, risk_measures, 21, concolic=True)
