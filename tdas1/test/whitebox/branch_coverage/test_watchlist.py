"""Branch coverage. Tool: unittest.

Follow both exits at each decision about saved codes and actions.
"""

import unittest

from investment_assistant.products import watchlist as run

KNOWN = {"K": {}, "Y": {}}


class TestWatchlistBranches(unittest.TestCase):
    def test_bypass_or_scan(self):
        saved = ("Y", "K", "Y")
        self.assertEqual(run(KNOWN, saved, "clear"), [])
        self.assertEqual(run(KNOWN, saved), ["Y", "K"])
        self.assertEqual(run(KNOWN, saved, "remove", "Y"), ["K"])
        with self.assertRaises(ValueError):
            run(KNOWN, saved, "clear", "Y")

    def test_append_against_membership(self):
        for saved in ([], ["K"], ["K", "K"]):
            with self.subTest(saved=saved):
                self.assertEqual(run(KNOWN, saved, "add", "K"), ["K"])
        with self.assertRaises(ValueError):
            run(KNOWN, [], "add", "Z")

    def test_action_collection_and_code_guards(self):
        with self.assertRaises(TypeError):
            run(KNOWN, "Y")
        for args in (([], "update"), ([], "add", 1), ([], "remove", " "),
                     ([None],), (["\t"],)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                run(KNOWN, *args)
