"""NED-02 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
L (lump_sum), C (monthly_contribution), R (annual_rate), Y (years),
A (annual_fee) and B (other_fee). F is the value without fees and P is
cost_percent, both symbolic expressions. The loop does not decide a branch.

Symbolic tree (yes branch first):

A < 0
|-- yes: P1 ValueError
`-- no: A > 10
    |-- yes: P2 ValueError
    `-- no: B < 0
        |-- yes: P3 ValueError
        `-- no: B > 10
            |-- yes: P4 ValueError
            `-- no: L, C, R or Y invalid in project_growth
                |-- yes: P5 ValueError
                `-- no: F > 0
                    |-- no: none, then compare fees: P6, P7, P8
                    `-- yes: P = 0
                        |-- yes: none, then compare fees: P9, P10, P11
                        `-- no: P < 5
                            |-- yes: low, then fees: P12, P13, P14
                            `-- no: P < 15
                                |-- yes: medium, then fees: P15 to P17
                                `-- no: high, then fees: P18 to P20

"Compare fees" is A < B (current), else A > B (other), else same. The
solution to each path condition is in the lists below.

Infeasible path: F = 0 with P above 0, because P stays 0 when F is 0.
"""

import unittest

from investment_assistant.calculators import fee_impact

# Path, solution (L, C, R, Y, A, B).
ERROR_PATHS = [
    ("P1", (1000, 0, 5, 1, -1, 1)),
    ("P2", (1000, 0, 5, 1, 11, 1)),
    ("P3", (1000, 0, 5, 1, 1, -1)),
    ("P4", (1000, 0, 5, 1, 1, 11)),
    ("P5", (1000, 0, 5, 0, 1, 1)),
]

# Path, solution (L, C, R, Y, A, B), impact, cheaper option.
VALID_PATHS = [
    ("P6", (1, 0, -99.99, 60, 0, 1), "none", "current"),
    ("P7", (1, 0, -99.99, 60, 1, 0), "none", "other"),
    ("P8", (1, 0, -99.99, 60, 1, 1), "none", "same"),
    ("P9", (1000, 0, 5, 1, 0, 1), "none", "current"),
    ("P10", (1000, 0, 5, 1, 0.001, 0), "none", "other"),
    ("P11", (1000, 0, 5, 1, 0, 0), "none", "same"),
    ("P12", (1000, 0, 5, 1, 1, 2), "low", "current"),
    ("P13", (1000, 0, 5, 1, 1, 0), "low", "other"),
    ("P14", (1000, 0, 5, 1, 1, 1), "low", "same"),
    ("P15", (1000, 0, 5, 10, 1, 2), "medium", "current"),
    ("P16", (1000, 0, 5, 10, 1, 0), "medium", "other"),
    ("P17", (1000, 0, 5, 10, 1, 1), "medium", "same"),
    ("P18", (1000, 0, 5, 20, 1, 2), "high", "current"),
    ("P19", (1000, 0, 5, 20, 1, 0), "high", "other"),
    ("P20", (1000, 0, 5, 20, 1, 1), "high", "same"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path in the symbolic tree."""

    def test_p1_to_p5_end_in_errors(self):
        """Expected: ValueError."""
        for path, inputs in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    fee_impact(*inputs)

    def test_p6_to_p20_return_a_result(self):
        """Expected: the impact and cheaper option listed above."""
        for path, inputs, impact, cheaper_option in VALID_PATHS:
            with self.subTest(path=path):
                result = fee_impact(*inputs)
                self.assertEqual(impact, result["impact"])
                self.assertEqual(cheaper_option, result["cheaper_option"])


if __name__ == "__main__":
    unittest.main()
