"""Loop testing. Tool: unittest.

Loop counts, final match and early exit for catalogue traversal.
"""

import unittest

from investment_assistant.products import catalogue_search


class TestCatalogueLoop(unittest.TestCase):
    def test_scan_through_last_record(self):
        for size in (0, 1, 2, 3, 10):
            with self.subTest(items=size):
                rows = {f"C{i}": dict(name="Oak", kind="fund", price=i)
                        for i in range(size)}
                self.assertEqual(list(catalogue_search(rows)), list(rows))
                last = f"C{size - 1}"
                found = catalogue_search(rows, last, "fund")
                self.assertEqual(list(found), [last] if size else [])

    def test_continue_and_abort_positions(self):
        rows = {str(i): dict(name="Test", kind="bond", price=i)
                for i in range(10)}
        kept = catalogue_search(rows, minimum=2, maximum=7)
        self.assertEqual(list(kept), list("234567"))
        for position in ("0", "5", "9"):
            with self.subTest(exit_at=position):
                broken = {**rows, position: dict(name="Bad", price=-1)}
                with self.assertRaisesRegex(ValueError, "Invalid price"):
                    catalogue_search(broken)
