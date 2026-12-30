"""RHEMA-05 saving the PIN: equivalence partitioning.

Partitions: no file, a good file and a damaged file. The hash is tested with
the same and with different PINs and salts.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import (
    create_pin, hash_pin, load_pin, save_pin)
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class PinFilePartitions(PinFileTestCase):

    def test_no_file(self):
        self.assertIsNone(load_pin(self.path))

    def test_saved_pin_is_loaded(self):
        save_pin(RECORD, self.path)
        self.assertEqual(load_pin(self.path), RECORD)

    def test_pin_itself_is_not_saved(self):
        save_pin(create_pin("25802580", "25802580"), self.path)
        with open(self.path, encoding="utf-8") as file:
            self.assertNotIn("25802580", file.read())

    def test_damaged_files(self):
        for data in ("", "not json", 5, [], {}, {"salt": "ab"}):
            with self.subTest(data=data):
                self.check_damaged(data)


class HashPartitions(unittest.TestCase):

    def test_same_pin_and_salt(self):
        self.assertEqual(hash_pin("2580", "ab12"), hash_pin("2580", "ab12"))

    def test_different_pin(self):
        self.assertNotEqual(
            hash_pin("2580", "ab12"), hash_pin("2581", "ab12"))

    def test_different_salt(self):
        self.assertNotEqual(
            hash_pin("2580", "ab12"), hash_pin("2580", "ab13"))


if __name__ == "__main__":
    unittest.main()
