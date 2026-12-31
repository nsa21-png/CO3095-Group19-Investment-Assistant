"""NED-05 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried is then negated and solved to reach a
new path. The symbols and paths are the same as in the symbolic execution
tests.

Start: one sale with a gain of 2000 and I = 10000. The path condition of
the starting input is N >= 1, N <= 20, I >= 0, R1 >= 0, C1 >= 0, R1 > C1,
no second sale, G > 0 and G <= 3000.

Run  Negated constraint                    Change to the input    Path
1    none, starting input                  none                   P6
2    G <= 3000 of run 1                    G = 8000               P7
3    fits the band of run 2                I = 35000              P9
4    I < 37700 of run 3                    I = 40000              P8
5    no second sale of run 4               sale 2 gains 500       P15
6    I >= 37700 of run 5                   I = 35000              P16
7    more than the band of run 6           I = 10000              P14
8    G > 3000 of run 7                     G = 2000               P13
9    R2 > C2 of run 8                      sale 2 loses 1000      P18
10   G <= 3000 of run 9                    G = 8000               P19
11   fits the band of run 10               I = 35000              P21
12   I < 37700 of run 11                   I = 40000              P20
13   G > 0 of run 12                       G = -500               P17
14   C2 >= 0 of run 13                     C2 = -1                P12
15   R2 >= 0 of run 14                     R2 = -1                P11
16   R1 > C1 of run 15                     sale 1 loses 1000      P22
17   R2 < 0 of run 16                      sale 2 loses 1000      P29
18   R2 <= C2 of run 17                    sale 2 gains 500       P24
19   G <= 0 of run 18                      G = 2000               P25
20   G <= 3000 of run 19                   G = 8000               P27
21   I >= 37700 of run 20                  I = 35000              P28
22   more than the band of run 21          I = 10000              P26
23   C2 >= 0 of run 22                     C2 = -1                P23
24   second sale of run 23                 no second sale         P10
25   C1 >= 0 of run 24                     C1 = -1                P5
26   R1 >= 0 of run 25                     R1 = -1                P4
27   I >= 0 of run 26                      I = -1                 P3
28   N <= 20 of run 27                     21 sales               P2
29   N >= 1 of run 27                      no sales               P1

Negating G > 0 of run 1 has no solution, because one sale at a gain cannot
give a loss overall. The same is true after two gains, and of G <= 0 after
losses only. After run 29 every constraint has been negated within the
limit of 2 passes, so the search stops. It reaches the same 29 paths as
symbolic execution.
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

GAIN = (1500, 1000)
LOSS = (1000, 2000)

# Run, sales, income, net gain, outcome.
VALID_RUNS = [
    (1, [(3000, 1000)], 10000, 2000, "within allowance"),
    (2, [(9000, 1000)], 10000, 8000, "basic rate"),
    (3, [(9000, 1000)], 35000, 8000, "both rates"),
    (4, [(9000, 1000)], 40000, 8000, "higher rate"),
    (5, [(9000, 1000), GAIN], 40000, 8500, "higher rate"),
    (6, [(9000, 1000), GAIN], 35000, 8500, "both rates"),
    (7, [(9000, 1000), GAIN], 10000, 8500, "basic rate"),
    (8, [(2500, 1000), GAIN], 10000, 2000, "within allowance"),
    (9, [(2500, 1000), LOSS], 10000, 500, "within allowance"),
    (10, [(10000, 1000), LOSS], 10000, 8000, "basic rate"),
    (11, [(10000, 1000), LOSS], 35000, 8000, "both rates"),
    (12, [(10000, 1000), LOSS], 40000, 8000, "higher rate"),
    (13, [GAIN, LOSS], 40000, -500, "no gain"),
    (17, [LOSS, LOSS], 40000, -2000, "no gain"),
    (18, [LOSS, GAIN], 40000, -500, "no gain"),
    (19, [LOSS, (4000, 1000)], 40000, 2000, "within allowance"),
    (20, [LOSS, (10000, 1000)], 40000, 8000, "higher rate"),
    (21, [LOSS, (10000, 1000)], 35000, 8000, "both rates"),
    (22, [LOSS, (10000, 1000)], 10000, 8000, "basic rate"),
    (24, [LOSS], 10000, -1000, "no gain"),
]

# Run, sales, income, start of the error message.
ERROR_RUNS = [
    (14, [GAIN, (1000, -1)], 40000, "Sale amounts"),
    (15, [GAIN, (-1, 2000)], 40000, "Sale amounts"),
    (16, [LOSS, (-1, 2000)], 40000, "Sale amounts"),
    (23, [LOSS, (10000, -1)], 10000, "Sale amounts"),
    (25, [(1000, -1)], 10000, "Sale amounts"),
    (26, [(-1, 2000)], 10000, "Sale amounts"),
    (27, [LOSS], -1, "Taxable income"),
    (28, [LOSS] * 21, 10000, "Enter from 1"),
    (29, [], 10000, "Enter from 1"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: the net gain and outcome listed above."""
        for number, sales, income, net_gain, outcome in VALID_RUNS:
            with self.subTest(run=number):
                result = estimate_capital_gains_tax(sales, income)
                self.assertEqual(net_gain, result["net_gain"])
                self.assertEqual(outcome, result["outcome"])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, sales, income, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    estimate_capital_gains_tax(sales, income)


if __name__ == "__main__":
    unittest.main()
