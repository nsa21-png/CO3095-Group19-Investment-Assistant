"""Mutation testing. Tool: unittest.

Check 12 single-edit mutants of watchlist against branch tests.
"""

import unittest

from tdas1.mutations import check_mutants
from tdas1.test.whitebox.branch_coverage import (
    test_watchlist as suite,
)

CHANGES = [
    ('item == code', 'item != code'),
    ('code not in result', 'code in result'),
    ('action not in', 'action in'),
    ('code not in catalogue', 'code in catalogue'),
    ('item not in result', 'item in result'),
    ('action == "clear"', 'action != "clear"'),
    ('not code.strip()', 'code.strip()'),
    ('not item.strip()', 'item.strip()'),
    ('code is not None', 'code is None'),
    ('return result', 'return []'),
    ('action == "add"', 'action != "add"'),
    ('action == "remove"', 'action != "remove"'),
]


class TestWatchlistMutations(unittest.TestCase):
    def test_kill_watchlist_mutants(self):
        check_mutants(self, suite, CHANGES)
