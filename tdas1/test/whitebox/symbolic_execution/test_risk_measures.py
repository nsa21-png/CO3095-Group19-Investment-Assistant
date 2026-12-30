"""Symbolic execution. Tool: unittest.

Verify each input against the bounded decision tree.
"""

import unittest

from investment_assistant.products import risk_measures
from tdas1.path_checks import check_tree


class TestRiskMeasures(unittest.TestCase):
    def test_symbolic_witnesses(self):
        check_tree(self, risk_measures, 21, concolic=False)
