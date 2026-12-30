"""Checks shared by the test packages."""

import copy
import inspect
import sys
import unittest


class FunctionTestCase(unittest.TestCase):
    """Run one function with a valid seed input and a few changes.

    A test class sets function and seed. Each test then names only the
    inputs it changes and the result it expects.
    """

    function = None
    seed = {}

    def outcome(self, function, changes):
        """Return the result, or the message of a ValueError."""
        data = copy.deepcopy({**self.seed, **changes})
        try:
            return function(**data)
        except ValueError as error:
            return str(error)

    def check(self, expected, **changes):
        """Check the listed parts of the result."""
        result = self.outcome(self.function, changes)
        self.assertIsInstance(result, dict, f"Got an error: {result}")
        actual = {key: result[key] for key in expected}
        self.assertEqual(actual, expected)

    def check_error(self, message, **changes):
        """Check that ValueError is raised with this text in it."""
        result = self.outcome(self.function, changes)
        self.assertIsInstance(result, str, "No error was raised.")
        self.assertIn(message, result)

    def check_killed(self, original, mutated, expected, **changes):
        """Check that an input separates a mutant from the original.

        expected is a dictionary, or text from the error message.
        """
        self.assertTrue(
            self.matches(self.outcome(self.function, changes), expected)
        )
        mutant = self.make_mutant(original, mutated)
        try:
            result = self.outcome(mutant, changes)
        except (TypeError, ZeroDivisionError, IndexError) as error:
            result = repr(error)
        self.assertFalse(self.matches(result, expected), "Mutant survived.")

    def make_mutant(self, original, mutated):
        """Return a copy of the function with one piece of code replaced."""
        source = inspect.getsource(self.function)
        self.assertEqual(source.count(original), 1, original)
        names = dict(vars(sys.modules[self.function.__module__]))
        exec(source.replace(original, mutated), names)
        return names[self.function.__name__]

    @staticmethod
    def matches(result, expected):
        """True if the result has the expected values or error text."""
        if isinstance(expected, str):
            return isinstance(result, str) and expected in result
        return isinstance(result, dict) and all(
            result[key] == value for key, value in expected.items()
        )
