"""NED-03 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
A (amount_invested), N (number of yearly values), V1 and V2 (the values) and
I (inflation_rate). G is the real annualised return, a symbolic expression.
The loop is unrolled once, and a second time only for V1 = 0, because that
is the only way to make "previous > 0" false.

Symbolic tree (yes branch first):

A <= 0
|-- yes: P1 ValueError
`-- no: N < 1
    |-- yes: P2 ValueError
    `-- no: N > 60
        |-- yes: P3 ValueError
        `-- no: I <= -100
            |-- yes: P4 ValueError
            `-- no: I > 100
                |-- yes: P5 ValueError
                `-- no: V1 < 0
                    |-- yes: P6 ValueError
                    `-- no: N = 2 and V1 = 0
                        |-- yes: V2 < 0
                        |   |-- yes: P7 ValueError
                        |   `-- no: G > 0
                        |       |-- yes: P8 ahead
                        |       `-- no: G < 0
                        |           |-- yes: P9 behind
                        |           `-- no: P10 level
                        `-- no: G > 0
                            |-- yes: P11 ahead
                            `-- no: G < 0
                                |-- yes: P12 behind
                                `-- no: P13 level

The solution to each path condition is in the lists below.

Infeasible path: "previous > 0" false on the first pass needs A <= 0, which
has already raised an error at P1.
"""

import unittest

from investment_assistant.calculators import calculate_returns

# Path, solution (A, values, I).
ERROR_PATHS = [
    ("P1", (0, [1050], 3)),
    ("P2", (1000, [], 3)),
    ("P3", (1000, [1050] * 61, 3)),
    ("P4", (1000, [1050], -100)),
    ("P5", (1000, [1050], 101)),
    ("P6", (1000, [-1], 3)),
    ("P7", (1000, [0, -1], 3)),
]

# Path, solution (A, values, I), outcome.
VALID_PATHS = [
    ("P8", (1000, [0, 1210], 3), "ahead of inflation"),
    ("P9", (1000, [0, 900], 3), "behind inflation"),
    ("P10", (1000, [0, 1060.9], 3), "level with inflation"),
    ("P11", (1000, [1050], 3), "ahead of inflation"),
    ("P12", (1000, [900], 3), "behind inflation"),
    ("P13", (1000, [1030], 3), "level with inflation"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path in the symbolic tree."""

    def test_p1_to_p7_end_in_errors(self):
        """Expected: ValueError."""
        for path, inputs in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    calculate_returns(*inputs)

    def test_p8_to_p13_return_a_result(self):
        """Expected: the outcome listed above."""
        for path, inputs, outcome in VALID_PATHS:
            with self.subTest(path=path):
                result = calculate_returns(*inputs)
                self.assertEqual(outcome, result["outcome"])


if __name__ == "__main__":
    unittest.main()
