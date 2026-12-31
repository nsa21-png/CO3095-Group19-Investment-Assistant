"""NED-07 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are A
(age), R (retirement age), S (savings), C (monthly contribution), G (yearly
growth), T (target income) and P (State Pension). L is the savings left at
the start of a year. D is what is needed from savings that year: T before
67, then max(0, T - P). Rounding is ignored.

project_growth has its own tree from NED-01, so here it is one decision: it
either raises an error or returns the savings at retirement.

Symbolic tree (yes branch first):

A < 18
|-- yes: P1 ValueError
`-- no: A >= R
    |-- yes: P2 ValueError
    `-- no: R > 75
        |-- yes: P3 ValueError
        `-- no: T <= 0
            |-- yes: P4 ValueError
            `-- no: P < 0
                |-- yes: P5 ValueError
                `-- no: project_growth raises an error
                    |-- yes: P6 ValueError
                    `-- no: R >= 67
                        |-- yes: L < D in some year
                        |   |-- yes: P7 short from that year on
                        |   `-- no: P8 never short
                        `-- no: L < D in some year before 67
                            |-- yes: T > P
                            |   |-- yes: P9 short from then on
                            |   `-- no: P10 short until 67
                            `-- no: L < D in some year from 67
                                |-- yes: P11 short from that year on
                                `-- no: P12 never short

The loop runs 15 to 71 times, so paths that differ only in which year comes
first are put in one group. Once L < D, all of the savings are used and
L = 0. D stays above 0 in every later year, except when the State Pension
starts and covers the target (T <= P). That gives the 12 groups above, and
all of them are feasible.
"""

import unittest

from investment_assistant.calculators import project_retirement_income

# Path, inputs in the order A, R, S, C, G, T, P, start of the message.
ERROR_PATHS = [
    ("P1", (17, 67, 1000, 0, 0, 20000, 12000), "Your age must"),
    ("P2", (67, 67, 1000, 0, 0, 20000, 12000), "Your age must"),
    ("P3", (40, 76, 1000, 0, 0, 20000, 12000), "Retirement age cannot"),
    ("P4", (40, 67, 1000, 0, 0, 0, 12000), "Enter a target income"),
    ("P5", (40, 67, 1000, 0, 0, 20000, -1), "Enter a target income"),
    ("P6", (40, 67, -1, 0, 0, 20000, 12000), "Lump sum cannot"),
]

# Path, inputs with A = R - 1, C = 0 and G = 0 left out, first age that is
# short, income that year, income in the last year.
VALID_PATHS = [
    ("P7", (67, 45000, 20000, 12000), 72, 17000, 12000),
    ("P8", (67, 184000, 20000, 12000), None, None, 20000),
    ("P9", (65, 30000, 20000, 12000), 66, 10000, 12000),
    ("P10", (65, 30000, 20000, 20000), 66, 10000, 20000),
    ("P11", (65, 50000, 20000, 12000), 68, 14000, 12000),
    ("P12", (65, 224000, 20000, 12000), None, None, 20000),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path group in the symbolic tree."""

    def test_paths_that_end_in_errors(self):
        """P1 to P6. Expected: ValueError with the message above."""
        for path, inputs, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    project_retirement_income(*inputs)

    def test_paths_that_return_a_result(self):
        """P7 to P12. Expected: the ages and incomes listed above."""
        for path, inputs, short_from, income, last_income in VALID_PATHS:
            retirement_age, savings, target, pension = inputs
            with self.subTest(path=path):
                result = project_retirement_income(
                    retirement_age - 1, retirement_age, savings, 0, 0,
                    target, pension)
                self.assertEqual(short_from, result["short_from"])
                self.assertEqual(last_income, result["incomes"][-1][1])
                if short_from is not None:
                    self.assertIn((short_from, income), result["incomes"])


if __name__ == "__main__":
    unittest.main()
