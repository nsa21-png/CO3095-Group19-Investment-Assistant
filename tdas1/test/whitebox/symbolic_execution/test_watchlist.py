"""Symbolic execution. Tool: unittest.

Check each bounded path constraint and its expected outcome.
"""

import unittest

from investment_assistant.products import watchlist
from tdas1.path_checks import check_tree, report_rows


class TestWatchlistSymbolic(unittest.TestCase):
    def test_watchlist_bounded_paths(self):
        check_tree(self, watchlist, 41, concolic=False)

    def test_report_one_iteration_bound(self):
        # The report is an extract. Keep the longer traces in the suite.
        rows = report_rows()
        self.assertEqual(len(rows), 20)
        self.assertEqual(sum("*+" in row[0] for _, row in rows), 10)
