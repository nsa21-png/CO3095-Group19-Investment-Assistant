"""Concolic testing. Tool: unittest.

Check concrete parent prefixes and the next negated predicate.
"""

import unittest

from investment_assistant.products import price_alerts
from tdas1.path_checks import check_tree


class TestPriceAlertsConcolic(unittest.TestCase):
    def test_price_alerts_prefix_flips(self):
        check_tree(self, price_alerts, 43, concolic=True)
