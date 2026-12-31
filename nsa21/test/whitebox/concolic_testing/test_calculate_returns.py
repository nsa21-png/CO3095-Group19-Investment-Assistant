"""NED-03 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to reach a new path.

Start: A = 1000, one value V1 = 1050, I = 3. G is the real annualised
return. The path condition of the starting input is c1 A > 0, c2 N >= 1,
c3 N <= 60, c4 I > -100, c5 I <= 100, c6 V1 >= 0, c7 G > 0.

Run  Negated constraint              Change to the input
1    none, starting input            none
2    c7 of run 1: G <= 0             V1 = 900
3    G < 0 of run 2: G >= 0          V1 = 1030
4    c6 of run 1: V1 < 0             V1 = -1
5    c5 of run 1: I > 100            I = 101
6    c4 of run 1: I <= -100          I = -100
7    c3 of run 1: N > 60             61 values
8    c2 of run 1: N < 1              no values
9    c1 of run 1: A <= 0             A = 0
10   V1 > 0 on a second pass: V1 = 0 values 0, 1210
11   G > 0 of run 10: G <= 0         values 0, 900
12   G < 0 of run 11: G >= 0         values 0, 1060.9
13   V2 >= 0 of run 10: V2 < 0       values 0, -1

After run 13 every constraint has been negated, so the search stops. It
reaches the same 13 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import calculate_returns

# Run, (A, values, I), outcome.
VALID_RUNS = [
    (1, (1000, [1050], 3), "ahead of inflation"),
    (2, (1000, [900], 3), "behind inflation"),
    (3, (1000, [1030], 3), "level with inflation"),
    (10, (1000, [0, 1210], 3), "ahead of inflation"),
    (11, (1000, [0, 900], 3), "behind inflation"),
    (12, (1000, [0, 1060.9], 3), "level with inflation"),
]

ERROR_RUNS = [
    (4, (1000, [-1], 3), "Yearly values"),
    (5, (1000, [1050], 101), "Inflation"),
    (6, (1000, [1050], -100), "Inflation"),
    (7, (1000, [1050] * 61, 3), "Enter values"),
    (8, (1000, [], 3), "Enter values"),
    (9, (0, [1050], 3), "Amount invested"),
    (13, (1000, [0, -1], 3), "Yearly values"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Runs 1 to 3 and 10 to 12: expected outcomes as listed above."""
        for number, inputs, outcome in VALID_RUNS:
            with self.subTest(run=number):
                result = calculate_returns(*inputs)
                self.assertEqual(outcome, result["outcome"])

    def test_runs_that_raise_an_error(self):
        """Runs 4 to 9 and 13: expected ValueError with the message."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    calculate_returns(*inputs)


if __name__ == "__main__":
    unittest.main()
