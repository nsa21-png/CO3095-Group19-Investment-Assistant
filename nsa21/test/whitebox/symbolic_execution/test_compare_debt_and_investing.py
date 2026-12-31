"""NED-08 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are B
(debt), I (debt interest), P (normal payment), S (spare money), G (growth)
and Y (years). F is the month the debt is cleared when it is paid first and
V is the month when investing comes first. D is the first option's result
less the second's.

Symbolic tree (yes branch first):

B <= 0 or S <= 0 or P < 0
|-- yes: P1 ValueError
`-- no: I < 0 or I > 100
    |-- yes: P2 ValueError
    `-- no: G <= -100 or G > 100
        |-- yes: P3 ValueError
        `-- no: Y < 1 or Y > 60
            |-- yes: P4 ValueError
            `-- no: first option, F <= 12Y
                |-- yes: second option, V <= 12Y
                |   |-- yes: D >= 1 P5, D <= -1 P6, otherwise P7
                |   `-- no:  D >= 1 P8, D <= -1 P9, otherwise P10
                `-- no: second option, V <= 12Y
                    |-- yes: infeasible
                    `-- no:  D >= 1 P11, D <= -1 P12, otherwise P13

The month loop runs 12Y times for each option. Paths that differ only in
the month the debt is cleared are put in one group. Clearing the debt only
when investing first is infeasible, because S > 0 means that the first
option always pays more. That gives 13 feasible path groups.

Solutions use P = 100, S = 100 and Y = 1. With no interest, B = 1200 takes
6 months or 12, B = 2000 takes 10 or more than 12, and B = 3000 takes more
than 12 both ways. Interest with no growth makes D positive, growth with no
interest makes it negative, and neither makes it 0.
"""

import unittest

from investment_assistant.calculators import compare_debt_and_investing

# Path, inputs in the order B, I, P, S, G, Y, start of the message.
ERROR_PATHS = [
    ("P1", (0, 5, 100, 100, 5, 1), "Enter a debt"),
    ("P2", (1000, 101, 100, 100, 5, 1), "Debt interest"),
    ("P3", (1000, 5, 100, 100, -100, 1), "Growth must"),
    ("P4", (1000, 5, 100, 100, 5, 61), "Years must"),
]

# Path, B, I, G, month F, month V, advice.
VALID_PATHS = [
    ("P5", 1000, 20, 0, 6, 11, "pay off debt"),
    ("P6", 1200, 0, 10, 6, 12, "invest"),
    ("P7", 1200, 0, 0, 6, 12, "no difference"),
    ("P8", 2000, 20, 0, 11, None, "pay off debt"),
    ("P9", 2000, 0, 10, 10, None, "invest"),
    ("P10", 2000, 0, 0, 10, None, "no difference"),
    ("P11", 3000, 20, 0, None, None, "pay off debt"),
    ("P12", 3000, 0, 10, None, None, "invest"),
    ("P13", 3000, 0, 0, None, None, "no difference"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path group in the symbolic tree."""

    def test_paths_that_end_in_errors(self):
        """P1 to P4. Expected: ValueError with the message above."""
        for path, inputs, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    compare_debt_and_investing(*inputs)

    def test_paths_that_return_a_result(self):
        """P5 to P13. Expected: the months and advice listed above."""
        for path, debt, interest, growth, first, second, advice in (
                VALID_PATHS):
            with self.subTest(path=path):
                result = compare_debt_and_investing(
                    debt, interest, 100, 100, growth, 1)
                self.assertEqual(first, result["debt_first_cleared"])
                self.assertEqual(second, result["invest_first_cleared"])
                self.assertEqual(advice, result["advice"])


if __name__ == "__main__":
    unittest.main()
