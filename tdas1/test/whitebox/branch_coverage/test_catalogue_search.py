"""Branch coverage. Tool: unittest.

Pair accepted and rejected inputs at the search decisions.
"""

import unittest

from investment_assistant.products import catalogue_search as run

ROWS = {
    "A1": dict(kind="fund", name="North", price=4),
    "P2": dict(kind="share", name="South", price=5),
    "Q3": dict(kind="fund", name="West", price=6),
}


class TestSearchBranches(unittest.TestCase):
    def test_name_code_neither_and_kind(self):
        self.assertEqual(list(run(ROWS, " WEST ")), ["Q3"])
        self.assertEqual(list(run(ROWS, "a1", "fund")), ["A1"])
        self.assertEqual(run(ROWS, "p2", "fund"), {})
        self.assertEqual(run(ROWS, "east"), {})

    def test_maximum_omitted_valid_or_reversed(self):
        self.assertEqual(list(run(ROWS, minimum=5)), ["P2", "Q3"])
        self.assertEqual(list(run(ROWS, minimum=5, maximum=5)), ["P2"])
        with self.assertRaises(ValueError):
            run(ROWS, minimum=6, maximum=4)

    def test_rejected_side_of_guards(self):
        with self.assertRaises(TypeError):
            run(ROWS, 10)
        for filters in (dict(kind=""), dict(minimum=True),
                        dict(maximum=float("inf")), dict(minimum=0.009)):
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                run(ROWS, **filters)
        damaged = {"A1": dict(ROWS["A1"], price=-5)}
        self.assertEqual(run(damaged, "missing"), {})
        with self.assertRaises(ValueError):
            run(damaged, "A1")
