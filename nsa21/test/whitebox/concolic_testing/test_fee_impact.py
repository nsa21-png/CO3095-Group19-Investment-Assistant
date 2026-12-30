"""NED-02 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to reach a new path.

Start: L = 1000, C = 0, R = 5, Y = 1, A = 1, B = 0. F is the value without
fees and P is cost_percent. The path condition of the starting input is
c1 A >= 0, c2 A <= 10, c3 B >= 0, c4 B <= 10, c5 L, C, R and Y valid,
c6 F > 0, c7 P not 0, c8 P < 5, c9 A >= B, c10 A > B.

Run  Negated constraint                 Change to the input
1    none, starting input               none
2    c10 of run 1: A = B                B = 1
3    c9 of run 1: A < B                 B = 2
4    c8 of run 1: P >= 5                Y = 10
5    A > B of run 4: A = B              Y = 10, B = 1
6    A >= B of run 4: A < B             Y = 10, B = 2
7    P < 15 of run 4: P >= 15           Y = 20
8    A > B of run 7: A = B              Y = 20, B = 1
9    A >= B of run 7: A < B             Y = 20, B = 2
10   c7 of run 1: P = 0                 A = 0.001
11   A > B of run 10: A = B             A = 0
12   A >= B of run 10: A < B            A = 0, B = 1
13   c6 of run 1: F = 0                 L = 1, R = -99.99, Y = 60
14   A > B of run 13: A = B             as run 13, B = 1
15   A >= B of run 13: A < B            as run 13, B = 2
16   c5 of run 1: Y invalid             Y = 0
17   c4 of run 1: B > 10                B = 11
18   c3 of run 1: B < 0                 B = -1
19   c2 of run 1: A > 10                A = 11
20   c1 of run 1: A < 0                 A = -1

After run 20 every constraint has been negated, so the search stops. It
reaches the same 20 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import fee_impact

# Run, (L, C, R, Y, A, B), impact, cheaper option.
VALID_RUNS = [
    (1, (1000, 0, 5, 1, 1, 0), "low", "other"),
    (2, (1000, 0, 5, 1, 1, 1), "low", "same"),
    (3, (1000, 0, 5, 1, 1, 2), "low", "current"),
    (4, (1000, 0, 5, 10, 1, 0), "medium", "other"),
    (5, (1000, 0, 5, 10, 1, 1), "medium", "same"),
    (6, (1000, 0, 5, 10, 1, 2), "medium", "current"),
    (7, (1000, 0, 5, 20, 1, 0), "high", "other"),
    (8, (1000, 0, 5, 20, 1, 1), "high", "same"),
    (9, (1000, 0, 5, 20, 1, 2), "high", "current"),
    (10, (1000, 0, 5, 1, 0.001, 0), "none", "other"),
    (11, (1000, 0, 5, 1, 0, 0), "none", "same"),
    (12, (1000, 0, 5, 1, 0, 1), "none", "current"),
    (13, (1, 0, -99.99, 60, 1, 0), "none", "other"),
    (14, (1, 0, -99.99, 60, 1, 1), "none", "same"),
    (15, (1, 0, -99.99, 60, 1, 2), "none", "current"),
]

ERROR_RUNS = [
    (16, (1000, 0, 5, 0, 1, 0), "Years"),
    (17, (1000, 0, 5, 1, 1, 11), "Other fee"),
    (18, (1000, 0, 5, 1, 1, -1), "Other fee"),
    (19, (1000, 0, 5, 1, 11, 0), "Annual fee"),
    (20, (1000, 0, 5, 1, -1, 0), "Annual fee"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Runs 1 to 15: expected results as listed above."""
        for number, inputs, impact, cheaper_option in VALID_RUNS:
            with self.subTest(run=number):
                result = fee_impact(*inputs)
                self.assertEqual(impact, result["impact"])
                self.assertEqual(cheaper_option, result["cheaper_option"])

    def test_runs_that_raise_an_error(self):
        """Runs 16 to 20: expected ValueError with the right message."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    fee_impact(*inputs)


if __name__ == "__main__":
    unittest.main()
