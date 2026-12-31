"""RHEMA-05 unlock: loop testing.

The loop asks for a PIN until it is right or the login is locked, so it runs
one to three times. With no PIN set, it does not run at all.

Tool: unittest, with input and print replaced by unittest.mock.
"""

import os
import tempfile
import unittest
from unittest.mock import patch

from investment_assistant.pin_login import create_pin, save_pin
from investment_assistant.pin_menu import unlock


class UnlockLoop(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "pin.json")

    def attempts(self, *pins):
        """Type the PINs. Return the result and how many were asked for."""
        save_pin(create_pin("2580", "2580"), self.path)
        with (patch("builtins.input", side_effect=pins) as typed,
              patch("builtins.print")):
            result = unlock(self.path)
        return result, typed.call_count

    def test_zero_iterations(self):
        with patch("builtins.input") as typed:
            self.assertTrue(unlock(self.path))
        typed.assert_not_called()

    def test_one_iteration(self):
        self.assertEqual(self.attempts("2580"), (True, 1))

    def test_two_iterations(self):
        self.assertEqual(self.attempts("1", "2580"), (True, 2))

    def test_three_iterations(self):
        self.assertEqual(self.attempts("1", "2", "2580"), (True, 3))

    def test_three_wrong_pins_end_the_loop(self):
        self.assertEqual(
            self.attempts("1", "2", "3", "2580"), (False, 3))


if __name__ == "__main__":
    unittest.main()
