"""NED-08 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried and has a solution is then negated and
solved to reach a new path. The symbols and paths are the same as in the
symbolic execution tests.

Start: B = 2000, I = 20, P = 100, S = 100, G = 0 and Y = 1. Its path
condition is valid amounts, interest, growth and years, F <= 12, V > 12 and
D >= 1.

Run  Negated constraint         New input                  Path
1    none, starting input       B = 2000, I = 20, G = 0    P8
2    D >= 1, run 1              I = 0                      P10
3    D > -1, run 2              G = 10                     P9
4    V > 12, run 3              B = 1200                   P6
5    D <= -1, run 4             G = 0                      P7
6    D < 1, run 5               B = 1000, I = 20           P5
7    F <= 12, run 6             B = 3000                   P11
8    D >= 1, run 7              I = 0                      P13
9    D > -1, run 8              G = 10                     P12
10   valid years, run 9         Y = 0                      P4
11   valid growth, run 10       G = 101                    P3
12   valid interest, run 11     I = -1                     P2
13   valid amounts, run 12      S = 0                      P1

Inputs that are not listed keep the value from the run before. After run 13
the only constraint left is V > 12 when F > 12, which has no solution. The
search reaches the same 13 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing

# Run, inputs in the order B, I, P, S, G, Y, month F, month V, advice.
VALID_RUNS = [
    (1, (2000, 20, 100, 100, 0, 1), 11, None, "pay off debt"),
    (2, (2000, 0, 100, 100, 0, 1), 10, None, "no difference"),
    (3, (2000, 0, 100, 100, 10, 1), 10, None, "invest"),
    (4, (1200, 0, 100, 100, 10, 1), 6, 12, "invest"),
    (5, (1200, 0, 100, 100, 0, 1), 6, 12, "no difference"),
    (6, (1000, 20, 100, 100, 0, 1), 6, 11, "pay off debt"),
    (7, (3000, 20, 100, 100, 0, 1), None, None, "pay off debt"),
    (8, (3000, 0, 100, 100, 0, 1), None, None, "no difference"),
    (9, (3000, 0, 100, 100, 10, 1), None, None, "invest"),
]

# Run, inputs, start of the error message.
ERROR_RUNS = [
    (10, (3000, 0, 100, 100, 10, 0), "Years must"),
    (11, (3000, 0, 100, 100, 101, 0), "Growth must"),
    (12, (3000, -1, 100, 100, 101, 0), "Debt interest"),
    (13, (3000, -1, 100, 0, 101, 0), "Enter a debt"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: the months and advice listed above."""
        for number, inputs, first, second, advice in VALID_RUNS:
            with self.subTest(run=number):
                result = compare_debt_and_investing(*inputs)
                self.assertEqual(first, result["debt_first_cleared"])
                self.assertEqual(second, result["invest_first_cleared"])
                self.assertEqual(advice, result["advice"])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    compare_debt_and_investing(*inputs)


if __name__ == "__main__":
    unittest.main()
