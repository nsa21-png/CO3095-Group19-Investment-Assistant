"""RHEMA-05 PIN menu: branch coverage.

Together the tests take every branch of pin_menu.py. The last two start the
whole program to check that the PIN protects it.

Tool: unittest, with input, print and the clock replaced by unittest.mock.
"""

import os
import runpy
import tempfile
import unittest
from unittest.mock import patch

import main
from investment_assistant import pin_menu
from investment_assistant.pin_login import create_pin, load_pin, save_pin


class PinMenuBranches(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "pin.json")

    def run_with(self, action, *answers, now=1000):
        """Return the result of an action and what it prints."""
        with (patch("builtins.input", side_effect=answers),
              patch("builtins.print") as output,
              patch("time.time", return_value=now)):
            result = action(self.path)
        text = "\n".join(str(call.args[0])
                         for call in output.call_args_list if call.args)
        return result, text

    def test_no_pin_set(self):
        self.assertEqual(self.run_with(pin_menu.unlock), (True, ""))

    def test_set_pin_then_log_in(self):
        _, text = self.run_with(pin_menu.set_pin, "2580", "2580")
        self.assertIn("PIN saved.", text)
        result, _ = self.run_with(pin_menu.unlock, "2580")
        self.assertTrue(result)

    def test_rejected_pin_keeps_the_old_one(self):
        save_pin(create_pin("2580", "2580"), self.path)
        before = load_pin(self.path)
        with self.assertRaisesRegex(ValueError, "do not match"):
            self.run_with(pin_menu.set_pin, "1470", "1471")
        self.assertEqual(load_pin(self.path), before)

    def test_wrong_pin_then_right_pin(self):
        save_pin(create_pin("2580", "2580"), self.path)
        result, text = self.run_with(pin_menu.unlock, "1111", "2580")
        self.assertTrue(result)
        self.assertEqual(text, "Wrong PIN. Attempts left: 2")

    def test_restarting_does_not_remove_the_lock(self):
        save_pin(create_pin("2580", "2580"), self.path)
        result, text = self.run_with(pin_menu.unlock, "1", "2", "3")
        self.assertFalse(result)
        self.assertIn("Too many wrong PINs", text)
        result, _ = self.run_with(pin_menu.unlock, "2580", now=1299)
        self.assertFalse(result)
        result, _ = self.run_with(pin_menu.unlock, "2580", now=1300)
        self.assertTrue(result)

    def test_damaged_file_keeps_people_out(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("damaged")
        result, text = self.run_with(pin_menu.unlock)
        self.assertFalse(result)
        self.assertIn("damaged", text)

    def start_program(self, *answers):
        """Run main.py in the test folder and return what it prints."""
        save_pin(create_pin("2580", "2580"), self.path)
        self.addCleanup(os.chdir, os.getcwd())
        program = os.path.abspath(main.__file__)
        os.chdir(os.path.dirname(self.path))
        with (patch("builtins.input", side_effect=answers),
              patch("builtins.print") as output):
            runpy.run_path(program, run_name="__main__")
        os.chdir(os.path.dirname(program))
        return "\n".join(str(call.args[0])
                         for call in output.call_args_list if call.args)

    def test_program_opens_with_the_right_pin(self):
        text = self.start_program("2580", "0")
        self.assertIn("Financial Investment Assistant", text)

    def test_program_stays_closed_with_wrong_pins(self):
        text = self.start_program("1", "2", "3")
        self.assertNotIn("Financial Investment Assistant", text)


if __name__ == "__main__":
    unittest.main()
