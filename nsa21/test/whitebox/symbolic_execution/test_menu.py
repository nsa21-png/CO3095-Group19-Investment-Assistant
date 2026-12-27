"""Text menu research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. T is the text typed
at the prompt, N is the number it stands for, K is the number of options and
E means the chosen option raises ValueError. Each loop is followed for one
pass, then left with a valid answer.

Symbolic tree for read_number (yes branch first):

T is not a number
|-- yes: P1 ask again
`-- no: N is finite
    |-- yes: P2 return N
    `-- no: P3 ask again

Symbolic tree for run_menu, with N as the choice:

N = 0
|-- yes: P4 return
`-- no: N < 0
    |-- yes: P5 message, show the menu again
    `-- no: N > K
        |-- yes: P6 message, show the menu again
        `-- no: E
            |-- yes: P7 error message, show the menu again
            `-- no: P8 option runs, show the menu again

Solutions: P1 T = abc, P2 T = 5, P3 T = nan, and with K = 2,
P4 N = 0, P5 N = -1, P6 N = 3, P7 N = 2, P8 N = 1.
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from investment_assistant import menu


def works():
    """An option that finishes normally."""
    print("Option ran.")


def fails():
    """An option that refuses its input."""
    raise ValueError("Refused.")


OPTIONS = [("Works", works), ("Fails", fails)]


def run_with(answers, function, *arguments):
    """Run a function with typed answers. Return its result and output."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=answers):
        with redirect_stdout(output):
            result = function(*arguments)
    return result, output.getvalue()


class TestMenuPaths(unittest.TestCase):
    """One case for each path in the two symbolic trees."""

    def test_read_number_paths(self):
        """P1 to P3: expected 5, with a message after P1 and P3."""
        cases = [("P1", ["abc", "5"], 1), ("P2", ["5"], 0),
                 ("P3", ["nan", "5"], 1)]
        for path, answers, messages in cases:
            with self.subTest(path=path):
                result, output = run_with(answers, menu.read_number, "N: ")
                self.assertEqual(5, result)
                self.assertEqual(messages, output.count("Please enter"))

    def test_run_menu_paths(self):
        """P4 to P8: expected the text for that path."""
        cases = [
            ("P4", ["0"], "0. Back or exit"),
            ("P5", ["-1", "0"], "not on the list"),
            ("P6", ["3", "0"], "not on the list"),
            ("P7", ["2", "0"], "Refused."),
            ("P8", ["1", "0"], "Option ran."),
        ]
        for path, answers, expected in cases:
            with self.subTest(path=path):
                _, output = run_with(answers, menu.run_menu, "Menu", OPTIONS)
                self.assertIn(expected, output)


if __name__ == "__main__":
    unittest.main()
