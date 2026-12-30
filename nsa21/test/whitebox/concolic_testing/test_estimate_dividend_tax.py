"""NED-06 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried and has a solution is then negated and
solved to reach a new path. The symbols and paths are the same as in the
symbolic execution tests.

Start: one dividend of 3000 and I = 29570, the example on GOV.UK. Its path
condition is N >= 1, N <= 50, I >= 0, D1 >= 0, no second dividend,
Y <= 125140, Y <= 100000, I >= A, basic band taxed, higher band not taxed
and additional band not taxed.

Run  Negated constraint                 New input             Path
1    none, starting input               3000, I = 29570       P9
2    higher band not taxed, run 1       2500, I = 49270       P11
3    basic band taxed, run 2            2500, I = 60570       P10
4    higher band taxed, run 3           500, I = 20000        P8
5    I >= A, run 4                      2000, I = 10000       P5
6    basic band not taxed, run 5        4500, I = 10570       P6
7    higher band not taxed, run 6       60000, I = 570        P7
8    Y <= 100000, run 7                 110020, I = 0         P12
9    I < A, run 8                       67260, I = 42760      P15
10   basic band taxed, run 9            2500, I = 108000      P14
11   higher band taxed, run 10          500, I = 109500       P13
12   Y <= 125140, run 11                500, I = 130000       P16
13   additional band not taxed, run 12  2500, I = 130000      P17
14   higher band not taxed, run 13      5000, I = 122640      P18
15   basic band not taxed, run 14       100000, I = 35200     P19
16   no second dividend, run 15         100 and -1, I = 0     P20
17   D2 < 0, run 16                     2000, I = 10000       P21
18   basic band not taxed, run 17       4500, I = 10570       P22
19   higher band not taxed, run 18      60000, I = 570        P23
20   I < A, run 19                      2500, I = 49270       P27
21   higher band taxed, run 20          3000, I = 29570       P25
22   basic band taxed, run 21           500, I = 20000        P24
23   higher band not taxed, run 22      2500, I = 60570       P26
24   Y <= 100000, run 23                2500, I = 108000      P30
25   higher band taxed, run 24          500, I = 109500       P29
26   basic band not taxed, run 25       67260, I = 42760      P31
27   I >= A, run 26                     110020, I = 0         P28
28   Y <= 125140, run 27                500, I = 130000       P32
29   additional band not taxed, run 28  2500, I = 130000      P33
30   higher band not taxed, run 29      5000, I = 122640      P34
31   basic band not taxed, run 30       100000, I = 35200     P35
32   D1 >= 0, run 31                    -1, I = 0             P4
33   I >= 0, run 32                     100, I = -1           P3
34   N <= 50, run 33                    51 dividends          P2
35   N >= 1, run 34                     no dividends          P1

From run 17 to run 31 the total shown is paid as two dividends. Some
negations have no solution, for example taxing the additional band when
Y <= 125140. After run 35 every other constraint has been negated within
the limit of 2 dividends, so the search stops. It reaches the same 35 paths
as symbolic execution.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax

# Run, dividends, other income, dividends covered by the Personal
# Allowance, tax.
VALID_RUNS = [
    (1, [3000], 29570, 0, 268.75),
    (2, [2500], 49270, 0, 590),
    (3, [2500], 60570, 0, 715),
    (4, [500], 20000, 0, 0),
    (5, [2000], 10000, 2000, 0),
    (6, [4500], 10570, 2000, 215),
    (7, [60000], 570, 12000, 7681.25),
    (8, [110020], 0, 7560, 27150.7),
    (9, [67260], 42760, 0, 23366.7),
    (10, [2500], 108000, 0, 715),
    (11, [500], 109500, 0, 0),
    (12, [500], 130000, 0, 0),
    (13, [2500], 130000, 0, 787),
    (14, [5000], 122640, 0, 1698.75),
    (15, [100000], 35200, 0, 35433.41),
    (17, [1000, 1000], 10000, 2000, 0),
    (18, [3500, 1000], 10570, 2000, 215),
    (19, [59000, 1000], 570, 12000, 7681.25),
    (20, [1500, 1000], 49270, 0, 590),
    (21, [2000, 1000], 29570, 0, 268.75),
    (22, [400, 100], 20000, 0, 0),
    (23, [1500, 1000], 60570, 0, 715),
    (24, [1500, 1000], 108000, 0, 715),
    (25, [400, 100], 109500, 0, 0),
    (26, [66260, 1000], 42760, 0, 23366.7),
    (27, [109020, 1000], 0, 7560, 27150.7),
    (28, [400, 100], 130000, 0, 0),
    (29, [1500, 1000], 130000, 0, 787),
    (30, [4000, 1000], 122640, 0, 1698.75),
    (31, [99000, 1000], 35200, 0, 35433.41),
]

# Run, dividends, other income, start of the error message.
ERROR_RUNS = [
    (16, [100, -1], 0, "Dividends cannot"),
    (32, [-1], 0, "Dividends cannot"),
    (33, [100], -1, "Other income"),
    (34, [100] * 51, 0, "Enter from 1"),
    (35, [], 0, "Enter from 1"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: the dividends covered and the tax listed above."""
        for number, dividends, income, covered, tax in VALID_RUNS:
            with self.subTest(run=number):
                result = estimate_dividend_tax(dividends, income)
                self.assertEqual(covered, result["covered"])
                self.assertEqual(tax, result["tax"])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, dividends, income, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    estimate_dividend_tax(dividends, income)


if __name__ == "__main__":
    unittest.main()
