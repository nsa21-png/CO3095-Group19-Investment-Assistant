"""NED-07 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried and has a solution is then negated and
solved to reach a new path. The symbols and paths are the same as in the
symbolic execution tests.

Start: A = 66, R = 67, S = 184000, C = 0, G = 0, T = 20000 and P = 12000.
Its path condition is A >= 18, A < R, R <= 75, T > 0, P >= 0, no error from
project_growth, R >= 67 and L >= D in every year.

Run  Negated constraint                 New input             Path
1    none, starting input               S = 184000, R = 67    P8
2    L >= D in every year, run 1        S = 45000             P7
3    R >= 67, run 2                     R = 65, S = 50000     P11
4    L < D from 67, run 3               S = 224000            P12
5    L >= D in years before 67, run 4   S = 30000             P9
6    T > P, run 5                       P = 20000             P10
7    no error, run 6                    S = -1                P6
8    P >= 0, run 7                      P = -1                P5
9    T > 0, run 8                       T = 0                 P4
10   R <= 75, run 9                     R = 76                P3
11   A < R, run 10                      A = 67, R = 67        P2
12   A >= 18, run 11                    A = 17                P1

Inputs that are not listed keep the value from the run before. After run 12
every constraint has been negated, so the search stops. It reaches the same
12 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import project_retirement_income

# Run, inputs in the order A, R, S, C, G, T, P, first age that is short,
# savings left at 90.
VALID_RUNS = [
    (1, (66, 67, 184000, 0, 0, 20000, 12000), None, 0),
    (2, (66, 67, 45000, 0, 0, 20000, 12000), 72, 0),
    (3, (64, 65, 50000, 0, 0, 20000, 12000), 68, 0),
    (4, (64, 65, 224000, 0, 0, 20000, 12000), None, 0),
    (5, (64, 65, 30000, 0, 0, 20000, 12000), 66, 0),
    (6, (64, 65, 30000, 0, 0, 20000, 20000), 66, 0),
]

# Run, inputs, start of the error message.
ERROR_RUNS = [
    (7, (64, 65, -1, 0, 0, 20000, 20000), "Lump sum cannot"),
    (8, (64, 65, -1, 0, 0, 20000, -1), "Enter a target income"),
    (9, (64, 65, -1, 0, 0, 0, -1), "Enter a target income"),
    (10, (64, 76, -1, 0, 0, 0, -1), "Retirement age cannot"),
    (11, (67, 67, -1, 0, 0, 0, -1), "Your age must"),
    (12, (17, 67, -1, 0, 0, 0, -1), "Your age must"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: the ages and savings listed above."""
        for number, inputs, short_from, left in VALID_RUNS:
            with self.subTest(run=number):
                result = project_retirement_income(*inputs)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual(left, result["left"])

    def test_state_pension_covers_the_target(self):
        """Runs 5 and 6 differ after 67. Expected: 12000, then 20000."""
        for number, income in [(5, 12000), (6, 20000)]:
            with self.subTest(run=number):
                result = project_retirement_income(*VALID_RUNS[number - 1][1])
                self.assertEqual((67, income), result["incomes"][2])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    project_retirement_income(*inputs)


if __name__ == "__main__":
    unittest.main()
