"""NED-09 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried and has a solution is then negated and
solved to reach a new path. The symbols and paths are the same as in the
symbolic execution tests.

Start: A = 2000, N = 2, G = 0, C = 0, F = 10 and M = 1. Its path condition
is every input valid, F > 0, M < N and D < 0.

Run  Negated constraint         New input                          Path
1    none, starting input       A = 2000, N = 2, F = 10, M = 1     P11
2    D < 0, run 1               A = 0.01                           P12
3    D <= 0, run 2              A = 12000, N = 12, G = 100         P10
4    M < N, run 3               A = 2000, N = 2, M = 2             P13
5    D > 0, run 4               G = 0                              P15
6    D >= 0, run 5              C = 10                             P14
7    F > 0, run 6               F = 0                              P8
8    D < 0, run 7               C = 0                              P9
9    D <= 0, run 8              G = 10                             P7
10   valid month, run 9         M = 0                              P6
11   valid fall, run 10         F = -1                             P5
12   valid interest, run 11     C = -1                             P4
13   valid growth, run 12       G = -100                           P3
14   valid months, run 13       N = 1                              P2
15   A > 0, run 14              A = 0                              P1

Inputs that are not listed keep the value from the run before. After run 15
every constraint has been negated, so the search stops. It reaches the same
15 paths as symbolic execution.
"""

import unittest

from investment_assistant.calculators import compare_lump_sum_and_drip_feed

# Run, inputs in the order A, N, G, C, F, M, option ahead.
VALID_RUNS = [
    (1, (2000, 2, 0, 0, 10, 1), "drip-feeding"),
    (2, (0.01, 2, 0, 0, 10, 1), "same"),
    (3, (12000, 12, 100, 0, 10, 1), "lump sum"),
    (4, (2000, 2, 100, 0, 10, 2), "lump sum"),
    (5, (2000, 2, 0, 0, 10, 2), "same"),
    (6, (2000, 2, 0, 10, 10, 2), "drip-feeding"),
    (7, (2000, 2, 0, 10, 0, 2), "drip-feeding"),
    (8, (2000, 2, 0, 0, 0, 2), "same"),
    (9, (2000, 2, 10, 0, 0, 2), "lump sum"),
]

# Run, inputs, start of the error message.
ERROR_RUNS = [
    (10, (2000, 2, 10, 0, 0, 0), "The fall must"),
    (11, (2000, 2, 10, 0, -1, 0), "Market fall"),
    (12, (2000, 2, 10, -1, -1, 0), "Cash interest"),
    (13, (2000, 2, -100, -1, -1, 0), "Annual rate"),
    (14, (2000, 1, -100, -1, -1, 0), "Months must"),
    (15, (0, 1, -100, -1, -1, 0), "Amount to invest"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: the option listed above."""
        for number, inputs, ahead in VALID_RUNS:
            with self.subTest(run=number):
                result = compare_lump_sum_and_drip_feed(*inputs)
                self.assertEqual(ahead, result["ahead"])

    def test_fall_in_the_last_month(self):
        """Runs 1 and 5. Expected: 1900 left, then 1800."""
        for number, drip_feed in [(1, 1900), (5, 1800)]:
            with self.subTest(run=number):
                result = compare_lump_sum_and_drip_feed(
                    *VALID_RUNS[number - 1][1])
                self.assertEqual(drip_feed, result["drip_feed"])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    compare_lump_sum_and_drip_feed(*inputs)


if __name__ == "__main__":
    unittest.main()
