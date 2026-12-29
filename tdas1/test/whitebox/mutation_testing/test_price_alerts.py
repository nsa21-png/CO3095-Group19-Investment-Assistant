"""Mutation testing. Tool: unittest.

Check 12 single-edit mutants of price_alerts against branch tests.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_price_alerts as suite,
)

CHANGES = [
    ('price < target', 'price <= target'),
    ('price > target', 'price >= target'),
    ('target is None', 'target is not None'),
    ('price is None', 'price is not None'),
    ('rule not in seen', 'rule in seen'),
    ('direction == "up"', 'direction != "up"'),
    ('code not in catalogue', 'code in catalogue'),
    ('direction not in', 'direction in'),
    ('return hits', 'return []'),
    ('seen.add(rule)', 'pass'),
    ('price < target', 'price > target'),
    ('price > target', 'price < target'),
]


class TestPriceAlertsMutations(unittest.TestCase):
    def test_kill_price_alerts_mutants(self):
        check_mutants(self, suite, CHANGES)
