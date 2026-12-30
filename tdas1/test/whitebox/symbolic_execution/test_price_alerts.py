"""Symbolic execution. Tool: unittest.

Check each bounded path constraint and its expected outcome.
"""

import unittest

from investment_assistant.products import price_alerts
from tdas1.path_checks import check_tree


class TestPriceAlertsSymbolic(unittest.TestCase):
    def test_price_alerts_bounded_paths(self):
        check_tree(self, price_alerts, 43, concolic=False)
