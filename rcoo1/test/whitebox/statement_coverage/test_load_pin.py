"""RHEMA-05 load_pin: statement coverage.

Together these inputs run every statement of the function at least once.

Tool: unittest.
"""

import unittest

from investment_assistant.pin_login import load_pin
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinStatements(PinFileTestCase):

    # Condition: not os.path.exists(path)
    def test_01_no_file(self):
        self.assertIsNone(load_pin(self.path))

    # Condition: json.load raises ValueError
    def test_02_not_json(self):
        self.check_damaged("not json")

    # Condition: set(record) != RECORD_KEYS
    def test_03_part_missing(self):
        self.check_damaged({"salt": "ab"})

    # Condition: every check passes
    def test_04_good_record(self):
        self.check_loaded(RECORD)


if __name__ == "__main__":
    unittest.main()
