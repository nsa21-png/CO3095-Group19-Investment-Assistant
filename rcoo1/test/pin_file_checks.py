"""Checks for load_pin and unlock shared by the test packages."""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

from investment_assistant.pin_login import create_pin, load_pin
from investment_assistant.pin_menu import unlock

RECORD = create_pin("2580", "2580")


class PinFileTestCase(unittest.TestCase):
    """Give each test an empty folder for its PIN file."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "pin.json")

    def write(self, data):
        """Write text as it is, or anything else as JSON."""
        text = data if isinstance(data, str) else json.dumps(data)
        with open(self.path, "w", encoding="utf-8") as file:
            file.write(text)

    def check_loaded(self, data):
        """Check that a good record is returned unchanged."""
        self.write(data)
        self.assertEqual(load_pin(self.path), data)

    def check_damaged(self, data):
        """Check that a damaged file is rejected."""
        self.write(data)
        with self.assertRaisesRegex(ValueError, "damaged"):
            load_pin(self.path)

    def unlock(self, *pins):
        """Type the PINs. Return the result and how many were asked for."""
        with (patch("builtins.input", side_effect=pins) as typed,
              patch("builtins.print")):
            result = unlock(self.path)
        return result, typed.call_count
