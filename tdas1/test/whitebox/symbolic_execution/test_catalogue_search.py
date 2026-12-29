"""Symbolic execution. Tool: unittest.

Check each bounded path constraint and its expected outcome.
"""

import unittest

from investment_assistant.products import catalogue_search
from tdas1.path_checks import check_tree


class TestCatalogueSearchSymbolic(unittest.TestCase):
    def test_catalogue_search_bounded_paths(self):
        check_tree(self, catalogue_search, 267, concolic=False)
