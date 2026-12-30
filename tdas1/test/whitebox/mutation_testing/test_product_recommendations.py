"""Mutation testing. Tool: unittest.

Change each decision or calculation independently and rerun the suite.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_product_recommendations as suite,
)

CHANGES = [
    ("budgets.keys() != kinds", "budgets.keys() == kinds"),
    ("type(value) is int", "isinstance(value, int)"),
    ("min(budgets.values()) < 0", "min(budgets.values()) <= 0"),
    ("not any(budgets.values())", "any(budgets.values())"),
    ("not code.strip()", "not code"),
    ("kind not in", "kind in"),
    ("price is None", "price is not None"),
    ("price == 0", "price < 0"),
    ("numerator * 100", "numerator * 10"),
    ("units == 0", "units <= 1"),
    ("change < picks", "change <= picks"),
    ('"units": units', '"units": units + 1'),
]


class TestOfferMutations(unittest.TestCase):
    def test_changed_decisions(self):
        check_mutants(self, suite, CHANGES)
