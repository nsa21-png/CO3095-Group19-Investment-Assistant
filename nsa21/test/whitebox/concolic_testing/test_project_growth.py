"""NED-01 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to reach a new path.

Start: L = 1000, C = 100, R = 5, Y = 1, S = False. Its path condition is
c1 L >= 0, c2 C >= 0, c3 not (L = 0 and C = 0), c4 R > -100, c5 R <= 100,
c6 Y >= 1, c7 Y <= 60, c8 not S, c9 G > 0.

Run  Negated constraint         New input (L, C, R, Y, S)   Result
1    none, starting input       1000, 100, 5, 1, F          gain
2    c9 of run 1: G <= 0        1000, 100, -5, 1, F         loss
3    G < 0 of run 2: G >= 0     1000, 100, 0, 1, F          no change
4    c8 of run 1: S             1000, 100, 5, 1, T          gain
5    G > 0 of run 4: G <= 0     1000, 100, -5, 1, T         loss
6    G < 0 of run 5: G >= 0     1000, 100, 0, 1, T          no change
7    c7 of run 1: Y > 60        1000, 100, 5, 61, F         ValueError
8    c6 of run 1: Y < 1         1000, 100, 5, 0, F          ValueError
9    c5 of run 1: R > 100       1000, 100, 101, 1, F        ValueError
10   c4 of run 1: R <= -100     1000, 100, -100, 1, F       ValueError
11   c3 of run 1: both are 0    0, 0, 5, 1, F               ValueError
12   c2 of run 1: C < 0         1000, -1, 5, 1, F           ValueError
13   c1 of run 1: L < 0         -1, 100, 5, 1, F            ValueError

Runs 3 and 6 keep "not G > 0" from the run before, so G must equal 0.
After run 13 every constraint has been negated, so the search stops. It
reaches the same 13 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import project_growth

VALID_RUNS = [
    (1, (1000, 100, 5, 1, False), 2277.26, "gain"),
    (2, (1000, 100, -5, 1, False), 2122.25, "loss"),
    (3, (1000, 100, 0, 1, False), 2200.00, "no change"),
    (4, (1000, 100, 5, 1, True), 2282.26, "gain"),
    (5, (1000, 100, -5, 1, True), 2117.25, "loss"),
    (6, (1000, 100, 0, 1, True), 2200.00, "no change"),
]

ERROR_RUNS = [
    (7, (1000, 100, 5, 61, False), "Years"),
    (8, (1000, 100, 5, 0, False), "Years"),
    (9, (1000, 100, 101, 1, False), "Annual rate"),
    (10, (1000, 100, -100, 1, False), "Annual rate"),
    (11, (0, 0, 5, 1, False), "Enter a lump sum"),
    (12, (1000, -1, 5, 1, False), "Monthly contribution"),
    (13, (-1, 100, 5, 1, False), "Lump sum"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Runs 1 to 6: expected values as listed above."""
        for run, inputs, final_value, outcome in VALID_RUNS:
            with self.subTest(run=run):
                result = project_growth(*inputs)
                self.assertAlmostEqual(
                    final_value, result["final_value"], places=2)
                self.assertEqual(outcome, result["outcome"])

    def test_runs_that_raise_an_error(self):
        """Runs 7 to 13: expected ValueError with the right message."""
        for run, inputs, message in ERROR_RUNS:
            with self.subTest(run=run):
                with self.assertRaisesRegex(ValueError, message):
                    project_growth(*inputs)


if __name__ == "__main__":
    unittest.main()
