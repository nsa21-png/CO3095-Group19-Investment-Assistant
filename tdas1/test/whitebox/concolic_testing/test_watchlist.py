"""Concolic testing. Tool: unittest.

Check concrete parent prefixes and the next negated predicate.
"""

import unittest

from investment_assistant.products import watchlist
from tdas1.path_checks import check_tree


class TestWatchlistConcolic(unittest.TestCase):
    def test_watchlist_prefix_flips(self):
        check_tree(self, watchlist, 41, concolic=True)
