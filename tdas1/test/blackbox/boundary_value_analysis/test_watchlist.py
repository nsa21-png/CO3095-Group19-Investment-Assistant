"""Boundary value analysis. Tool: unittest.

Boundaries are zero/one saved item and zero/one non-space character.
"""

import unittest

from investment_assistant.products import watchlist


class TestWatchlistBoundaries(unittest.TestCase):
    def test_transition_to_and_from_empty(self):
        catalogue = {"A": {}}
        single = watchlist(catalogue, [], "add", "A")
        self.assertEqual(single, ["A"])
        self.assertEqual(watchlist(catalogue, single, "add", "A"), single)
        self.assertEqual(watchlist(catalogue, single, "remove", "A"), [])
        self.assertEqual(watchlist(catalogue, [], "remove", "A"), [])
        self.assertEqual(watchlist(catalogue, [], "clear"), [])

    def test_minimum_code_length(self):
        for blank in ("", " ", "\t"):
            with self.subTest(code=blank):
                with self.assertRaises(ValueError):
                    watchlist({}, [], "remove", blank)
                with self.assertRaises(ValueError):
                    watchlist({}, [blank])
        self.assertEqual(watchlist({}, ("Z",)), ["Z"])
