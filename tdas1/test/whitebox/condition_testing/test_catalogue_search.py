"""Condition testing. Tool: unittest.

Isolate the terms of each AND / OR decision used to filter products.
"""

import unittest

from investment_assistant.products import catalogue_search

ROW = {"CAT": dict(name="Lion", kind="fund", price=13)}


class TestSearchConditions(unittest.TestCase):
    def test_code_miss_and_name_miss(self):
        # False/skip, True/False, True/True.
        for text, expected in [("cat", ROW), ("lion", ROW), ("dog", {})]:
            with self.subTest(text=text):
                self.assertEqual(catalogue_search(ROW, text), expected)

    def test_present_and_mismatch(self):
        for kind, expected in [(None, ROW), ("fund", ROW), ("bond", {})]:
            with self.subTest(kind=kind):
                self.assertEqual(catalogue_search(ROW, kind=kind), expected)
        for cap, expected in [(None, ROW), (14, ROW), (12, {})]:
            with self.subTest(cap=cap):
                self.assertEqual(catalogue_search(ROW, maximum=cap), expected)

    def test_upper_bound_invalid_or_reversed(self):
        # Undefined high must short-circuit before the comparison to low.
        for high in (False, 7):
            with self.subTest(maximum=high):
                with self.assertRaisesRegex(ValueError, "Invalid maximum"):
                    catalogue_search(ROW, minimum=8, maximum=high)
        self.assertFalse(catalogue_search(ROW, minimum=14, maximum=15))
