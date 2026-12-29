"""Concolic testing. Tool: unittest.

Check concrete parent prefixes and the next negated predicate.
"""

import unittest

from investment_assistant.products import catalogue_search
from tdas1.path_checks import check_tree


class TestCatalogueSearchConcolic(unittest.TestCase):
    def test_catalogue_search_prefix_flips(self):
        check_tree(self, catalogue_search, 267, concolic=True)
