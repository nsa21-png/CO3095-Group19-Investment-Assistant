"""RHEMA-05 load_pin: mutation testing.

Each test makes a copy of the function with one small fault, then checks
that a file tells the copy and the original apart.

UOI unary operator insertion, COR conditional and ROR relational operator
replacement.

Mutation score for these mutants = 4 killed / 4 = 100%.

Tool: unittest.
"""

import inspect
import unittest

from investment_assistant import pin_login
from rcoo1.test.pin_file_checks import PinFileTestCase, RECORD


class LoadPinMutants(PinFileTestCase):

    def outcome(self, function):
        """Return the result, or the name of the error raised."""
        try:
            return function(self.path)
        except (ValueError, TypeError, OSError) as error:
            return type(error).__name__

    def check_killed(self, original, mutated, expected):
        source = inspect.getsource(pin_login.load_pin)
        self.assertEqual(source.count(original), 1)
        names = dict(vars(pin_login))
        exec(source.replace(original, mutated), names)
        self.assertEqual(self.outcome(pin_login.load_pin), expected)
        self.assertNotEqual(self.outcome(names["load_pin"]), expected)

    def test_01_uoi(self):
        self.check_killed("if not os.path.exists", "if os.path.exists", None)

    def test_02_uoi(self):
        self.write(RECORD)
        self.check_killed("not isinstance", "isinstance", RECORD)

    def test_03_cor(self):
        self.write({"salt": "ab"})
        self.check_killed("dict) or", "dict) and", "ValueError")

    def test_04_ror(self):
        self.write(RECORD)
        self.check_killed("!= RECORD_KEYS", "== RECORD_KEYS", RECORD)


if __name__ == "__main__":
    unittest.main()
