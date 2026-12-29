"""Mutation testing. Tool: unittest.

Check 12 single-edit mutants of catalogue_search against branch tests.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_catalogue_search as suite,
)

CHANGES = [
    ('price < low', 'price <= low'),
    ('price > high', 'price >= high'),
    ('high < low', 'high <= low'),
    ('text not in code.casefold()', 'text in code.casefold()'),
    ('text not in name', 'text in name'),
    ('product["kind"] != kind', 'product["kind"] == kind'),
    ('kind not in', 'kind in'),
    ('low is None', 'low is not None'),
    ('price is None', 'price is not None'),
    ('return matches', 'return {}'),
    ('query.strip().casefold()', 'query.strip()'),
    ('high is None or', 'high is None and'),
]


class TestCatalogueSearchMutations(unittest.TestCase):
    def test_kill_catalogue_search_mutants(self):
        check_mutants(self, suite, CHANGES)
