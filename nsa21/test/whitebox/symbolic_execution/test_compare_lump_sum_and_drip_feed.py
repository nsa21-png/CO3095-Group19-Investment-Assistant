"""NED-09 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are A
(amount), N (months), G (yearly growth), C (cash interest), F (market fall)
and M (month of the fall). D is the lump sum's final value less the
drip-feeding value, rounded to pennies.

Symbolic tree (yes branch first):

A <= 0
|-- yes: P1 ValueError
`-- no: N < 2 or N > 60
    |-- yes: P2 ValueError
    `-- no: G <= -100 or G > 100
        |-- yes: P3 ValueError
        `-- no: C < 0 or C > 100
            |-- yes: P4 ValueError
            `-- no: F < 0 or F > 90
                |-- yes: P5 ValueError
                `-- no: M < 1 or M > N
                    |-- yes: P6 ValueError
                    `-- no: F > 0
                        |-- no: no fall in the loop
                        |       D > 0 P7, D < 0 P8, D = 0 P9
                        `-- yes: M < N
                            |-- yes: payments are made after the fall
                            |        D > 0 P10, D < 0 P11, D = 0 P12
                            `-- no: every payment is made before it
                                    D > 0 P13, D < 0 P14, D = 0 P15

The loop runs N times, from 2 to 60. When F > 0 the market falls on exactly
one pass, so paths that differ only in N or in which middle month it is are
put in one group. That gives 15 feasible path groups.

The factors in D come from growth, interest and the fall. Growth on its own
makes D positive, interest on its own makes it negative and a fall before
the last month makes it negative. A fall in the last month hits both
options equally, so it does not change the sign. For P12, A = 0.01 makes
the difference round to 0.
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed

# Path, inputs in the order A, N, G, C, F, M, start of the message.
ERROR_PATHS = [
    ("P1", (0, 2, 0, 0, 0, 1), "Amount to invest"),
    ("P2", (2000, 61, 0, 0, 0, 1), "Months must"),
    ("P3", (2000, 2, 101, 0, 0, 1), "Annual rate"),
    ("P4", (2000, 2, 0, 101, 0, 1), "Cash interest"),
    ("P5", (2000, 2, 0, 0, 91, 1), "Market fall"),
    ("P6", (2000, 2, 0, 0, 0, 3), "The fall must"),
]

# Path, inputs, final value of the lump sum, option ahead.
VALID_PATHS = [
    ("P7", (2000, 12, 10, 0, 0, 1), 2200, "lump sum"),
    ("P8", (2000, 2, 0, 10, 0, 1), 2000, "drip-feeding"),
    ("P9", (2000, 2, 0, 0, 0, 1), 2000, "same"),
    ("P10", (12000, 12, 100, 0, 10, 1), 20387.69, "lump sum"),
    ("P11", (2000, 2, 0, 0, 10, 1), 1800, "drip-feeding"),
    ("P12", (0.01, 2, 0, 0, 10, 1), 0.01, "same"),
    ("P13", (2000, 2, 100, 0, 10, 2), 1907.03, "lump sum"),
    ("P14", (2000, 2, 0, 10, 10, 2), 1800, "drip-feeding"),
    ("P15", (2000, 2, 0, 0, 10, 2), 1800, "same"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path group in the symbolic tree."""

    def test_paths_that_end_in_errors(self):
        """P1 to P6. Expected: ValueError with the message above."""
        for path, inputs, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    compare_lump_sum_and_drip_feed(*inputs)

    def test_paths_that_return_a_result(self):
        """P7 to P15. Expected: the value and option listed above."""
        for path, inputs, lump_sum, ahead in VALID_PATHS:
            with self.subTest(path=path):
                result = compare_lump_sum_and_drip_feed(*inputs)
                self.assertEqual(lump_sum, result["lump_sum"])
                self.assertEqual(ahead, result["ahead"])


if __name__ == "__main__":
    unittest.main()
