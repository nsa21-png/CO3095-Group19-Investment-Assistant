# Symbolic execution. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_paths(self):
        from tdas1.path_checks import check_tree

        check_tree(self, run, 27, concolic=False)
