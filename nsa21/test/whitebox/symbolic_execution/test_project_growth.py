"""NED-01 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
L (lump_sum), C (monthly_contribution), R (annual_rate), Y (years) and
S (pay_at_start). G is growth, a symbolic expression in L, C, R, Y and S.
The loops are unrolled for Y = 1, which gives 12 monthly steps.

Symbolic tree (yes branch first):

L < 0
|-- yes: P1 ValueError
`-- no: C < 0
    |-- yes: P2 ValueError
    `-- no: L = 0 and C = 0
        |-- yes: P3 ValueError
        `-- no: R <= -100
            |-- yes: P4 ValueError
            `-- no: R > 100
                |-- yes: P5 ValueError
                `-- no: Y < 1
                    |-- yes: P6 ValueError
                    `-- no: Y > 60
                        |-- yes: P7 ValueError
                        `-- no: S
                            |-- yes: G > 0
                            |   |-- yes: P8 gain
                            |   `-- no: G < 0
                            |       |-- yes: P9 loss
                            |       `-- no: P10 no change
                            `-- no: G > 0
                                |-- yes: P11 gain
                                `-- no: G < 0
                                    |-- yes: P12 loss
                                    `-- no: P13 no change

With V standing for "L >= 0, C >= 0, not (L = 0 and C = 0),
-100 < R <= 100, 1 <= Y <= 60", the path conditions and solutions are:

Path  Path condition                          Solution (L, C, R, Y, S)
P1    L < 0                                   -1, 100, 5, 1, F
P2    L >= 0, C < 0                           1000, -1, 5, 1, F
P3    L = 0, C = 0                            0, 0, 5, 1, F
P4    amounts valid, R <= -100                1000, 100, -100, 1, F
P5    amounts valid, R > 100                  1000, 100, 101, 1, F
P6    amounts and R valid, Y < 1              1000, 100, 5, 0, F
P7    amounts and R valid, Y > 60             1000, 100, 5, 61, F
P8    V, S, G > 0                             1000, 100, 5, 1, T
P9    V, S, G < 0                             1000, 100, -5, 1, T
P10   V, S, G = 0                             1000, 100, 0, 1, T
P11   V, not S, G > 0                         1000, 100, 5, 1, F
P12   V, not S, G < 0                         1000, 100, -5, 1, F
P13   V, not S, G = 0                         1000, 100, 0, 1, F

Infeasible path: leaving the years loop without entering it needs Y < 1,
which contradicts 1 <= Y in V.
"""

import unittest

from investment_assistant.calculators import project_growth


class TestSymbolicExecution(unittest.TestCase):
    """One test for each feasible path in the symbolic tree."""

    def assert_path(self, inputs, final_value, outcome):
        """Check the final value and outcome at the end of a path."""
        result = project_growth(*inputs)
        self.assertAlmostEqual(final_value, result["final_value"], places=2)
        self.assertEqual(outcome, result["outcome"])

    def test_p1_to_p7_end_in_errors(self):
        """Expected: ValueError with the message for that path."""
        paths = [
            ("P1", (-1, 100, 5, 1), "Lump sum"),
            ("P2", (1000, -1, 5, 1), "Monthly contribution"),
            ("P3", (0, 0, 5, 1), "Enter a lump sum"),
            ("P4", (1000, 100, -100, 1), "Annual rate"),
            ("P5", (1000, 100, 101, 1), "Annual rate"),
            ("P6", (1000, 100, 5, 0), "Years"),
            ("P7", (1000, 100, 5, 61), "Years"),
        ]
        for path, inputs, message in paths:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    project_growth(*inputs)

    def test_p8_start_gain(self):
        """Expected: 2282.26, gain."""
        self.assert_path((1000, 100, 5, 1, True), 2282.26, "gain")

    def test_p9_start_loss(self):
        """Expected: 2117.25, loss."""
        self.assert_path((1000, 100, -5, 1, True), 2117.25, "loss")

    def test_p10_start_no_change(self):
        """Expected: 2200.00, no change."""
        self.assert_path((1000, 100, 0, 1, True), 2200.00, "no change")

    def test_p11_end_gain(self):
        """Expected: 2277.26, gain."""
        self.assert_path((1000, 100, 5, 1, False), 2277.26, "gain")

    def test_p12_end_loss(self):
        """Expected: 2122.25, loss."""
        self.assert_path((1000, 100, -5, 1, False), 2122.25, "loss")

    def test_p13_end_no_change(self):
        """Expected: 2200.00, no change."""
        self.assert_path((1000, 100, 0, 1, False), 2200.00, "no change")


if __name__ == "__main__":
    unittest.main()
