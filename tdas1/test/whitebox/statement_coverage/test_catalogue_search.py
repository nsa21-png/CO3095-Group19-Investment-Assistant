"""Statement coverage. Tool: unittest.

Reach each filter statement in one scan and each raise in isolation.
"""

import unittest

from investment_assistant.products import catalogue_search


class TestSearchStatements(unittest.TestCase):
    def test_filter_pipeline_and_copy(self):
        rows = {
            "A": dict(kind="share", name="Pine", price=8),
            "B": dict(kind="bond", name="Oak", price=9),
            "C": dict(kind="bond", name="Pine", price=1),
            "D": dict(kind="bond", name="Pine", price=19),
            "E": dict(kind="bond", name="Pine", price=9.99),
        }
        kept = catalogue_search(rows, "pine", "bond", 8, 10)
        self.assertEqual(kept, {"E": rows["E"]})
        kept["E"]["price"] = 4
        self.assertEqual(rows["E"]["price"], 9.99)

    def test_error_statements(self):
        with self.assertRaisesRegex(TypeError, "Expected a text query"):
            catalogue_search({}, ["pine"])
        errors = [
            ({"kind": "loan"}, "Unknown product type"),
            ({"minimum": "0"}, "Invalid minimum"),
            ({"maximum": 1.234}, "Invalid maximum"),
        ]
        for arguments, message in errors:
            with self.subTest(arguments=arguments):
                with self.assertRaisesRegex(ValueError, message):
                    catalogue_search({}, **arguments)
        with self.assertRaisesRegex(ValueError, "Invalid price"):
            catalogue_search({"X": dict(name="Pine", price=-9)})
