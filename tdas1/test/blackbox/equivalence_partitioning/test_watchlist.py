"""Equivalence partitioning. Tool: unittest.

Partition requests by listing status, membership and input type.
"""

import unittest

from investment_assistant.products import watchlist


class TestWatchlistPartitions(unittest.TestCase):
    def test_listed_delisted_and_new(self):
        data = {"L": {}, "N": {}}
        saved = ("D", "L", "D")
        self.assertEqual(watchlist(data, saved), ["D", "L"])
        self.assertEqual(watchlist(data, saved, "remove", "D"), ["L"])
        self.assertEqual(watchlist(data, saved, "add", "L"), ["D", "L"])
        self.assertEqual(watchlist(data, saved, "add", "N"), ["D", "L", "N"])
        self.assertEqual(watchlist(data, saved, "clear"), [])
        with self.assertRaises(ValueError):
            watchlist(data, saved, "add", "D")

    def test_unsupported_requests(self):
        with self.assertRaises(TypeError):
            watchlist({}, {"D": True})
        for args in (([], "replace"), (["D"], "clear", "D"),
                     (["D"], "remove"), (["D", False], "view")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                watchlist({}, *args)
