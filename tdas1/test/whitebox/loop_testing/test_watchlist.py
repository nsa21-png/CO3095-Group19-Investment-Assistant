"""Loop testing. Tool: unittest.

Loop counts and removal at the beginning, middle and end.
"""

import unittest

from investment_assistant.products import watchlist


class TestSavedLoop(unittest.TestCase):
    def test_copy_zero_one_two_three_and_ten(self):
        for size in (0, 1, 2, 3, 10):
            with self.subTest(items=size):
                saved = [f"S{i}" for i in range(size)]
                result = watchlist({}, saved)
                self.assertEqual(result, saved)
                self.assertIsNot(result, saved)

    def test_multiple_skips_preserve_survivor_order(self):
        saved = list("AXBXAYZBAX")
        self.assertEqual(watchlist({}, saved, "remove", "X"), list("ABYZ"))
        for index in (0, 4, 9):
            with self.subTest(position=index):
                row = list("ABCDEFGHIJ")
                selected = row[index]
                expected = row[:index] + row[index + 1:]
                self.assertEqual(watchlist({}, row, "remove", selected),
                                 expected)

    def test_abort_before_append_on_invalid_entry(self):
        for index in (0, 5, 9):
            with self.subTest(index=index):
                row = list("ABCDEFGHIJ")
                row[index] = None
                with self.assertRaisesRegex(ValueError, "Invalid saved code"):
                    watchlist({"K": {}}, row, "add", "K")
