"""NED-05 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
N (number of sales) and I (taxable income). Each sale has R (amount
received) and C (amount paid), and the number after them says which sale it
is. G = the sum of R - C is the net gain. Rounding is ignored.

Symbolic tree (yes branch first):

N < 1
|-- yes: P1 ValueError
`-- no: N > 20
    |-- yes: P2 ValueError
    `-- no: I < 0
        |-- yes: P3 ValueError
        `-- no: pass 1, R1 < 0
            |-- yes: P4 ValueError
            `-- no: C1 < 0
                |-- yes: P5 ValueError
                `-- no: R1 > C1
                    |-- yes, N = 1: P6 to P9
                    |-- yes, N = 2: pass 2, P11 to P21
                    |-- no,  N = 1: P10
                    `-- no,  N = 2: pass 2, P22 to P29

Pass 2, drawn once after a gain and once after a loss in pass 1:

R2 < 0
|-- yes: ValueError                 P11 after a gain, P22 after a loss
`-- no: C2 < 0
    |-- yes: ValueError             P12 after a gain, P23 after a loss
    `-- no: R2 > C2, then the outcome tree below

Outcome tree, reached at the end of every path without an error:

G <= 0
|-- yes: no gain
`-- no: G <= 3000
    |-- yes: within allowance
    `-- no: G - 3000 <= 37700 - I
        |-- yes: basic rate
        `-- no: I >= 37700
            |-- yes: higher rate
            `-- no: both rates

Sales           No gain     Within   Basic   Higher   Both
gain            infeasible  P6       P7      P8       P9
loss            P10         infeasible, as G <= 0
gain, gain      infeasible  P13      P14     P15      P16
gain, loss      P17         P18      P19     P20      P21
loss, gain      P24         P25      P26     P27      P28
loss, loss      P29         infeasible, as G <= 0

The loop is limited to 2 passes. That gives 29 feasible paths. The solution
to each path condition is in the lists below.
"""

import unittest

from investment_assistant.calculators import estimate_capital_gains_tax

GAIN = (1500, 1000)
LOSS = (1000, 2000)

# Path, sales, income, start of the error message.
ERROR_PATHS = [
    ("P1", [], 0, "Enter from 1"),
    ("P2", [GAIN] * 21, 0, "Enter from 1"),
    ("P3", [GAIN], -1, "Taxable income"),
    ("P4", [(-1, 1000)], 0, "Sale amounts"),
    ("P5", [(1000, -1)], 0, "Sale amounts"),
    ("P11", [GAIN, (-1, 1000)], 0, "Sale amounts"),
    ("P12", [GAIN, (1000, -1)], 0, "Sale amounts"),
    ("P22", [LOSS, (-1, 1000)], 0, "Sale amounts"),
    ("P23", [LOSS, (1000, -1)], 0, "Sale amounts"),
]

# Path, sales, income, outcome, tax. A net gain of 8000 leaves 5000 to tax,
# which is 900 at 18%, 1200 at 24%, or 2700 x 18% + 2300 x 24% = 1038.
VALID_PATHS = [
    ("P6", [(3000, 1000)], 10000, "within allowance", 0),
    ("P7", [(9000, 1000)], 10000, "basic rate", 900),
    ("P8", [(9000, 1000)], 40000, "higher rate", 1200),
    ("P9", [(9000, 1000)], 35000, "both rates", 1038),
    ("P10", [LOSS], 10000, "no gain", 0),
    ("P13", [GAIN, (2500, 1000)], 10000, "within allowance", 0),
    ("P14", [GAIN, (8500, 1000)], 10000, "basic rate", 900),
    ("P15", [GAIN, (8500, 1000)], 40000, "higher rate", 1200),
    ("P16", [GAIN, (8500, 1000)], 35000, "both rates", 1038),
    ("P17", [GAIN, LOSS], 10000, "no gain", 0),
    ("P18", [(4000, 1000), LOSS], 10000, "within allowance", 0),
    ("P19", [(10000, 1000), LOSS], 10000, "basic rate", 900),
    ("P20", [(10000, 1000), LOSS], 40000, "higher rate", 1200),
    ("P21", [(10000, 1000), LOSS], 35000, "both rates", 1038),
    ("P24", [LOSS, GAIN], 10000, "no gain", 0),
    ("P25", [LOSS, (4000, 1000)], 10000, "within allowance", 0),
    ("P26", [LOSS, (10000, 1000)], 10000, "basic rate", 900),
    ("P27", [LOSS, (10000, 1000)], 40000, "higher rate", 1200),
    ("P28", [LOSS, (10000, 1000)], 35000, "both rates", 1038),
    ("P29", [LOSS, LOSS], 10000, "no gain", 0),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path in the symbolic tree."""

    def test_paths_that_end_in_errors(self):
        """Expected: ValueError with the message listed above."""
        for path, sales, income, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    estimate_capital_gains_tax(sales, income)

    def test_paths_that_return_a_result(self):
        """Expected: the outcome and tax listed above."""
        for path, sales, income, outcome, tax in VALID_PATHS:
            with self.subTest(path=path):
                result = estimate_capital_gains_tax(sales, income)
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(tax, result["tax"])


if __name__ == "__main__":
    unittest.main()
