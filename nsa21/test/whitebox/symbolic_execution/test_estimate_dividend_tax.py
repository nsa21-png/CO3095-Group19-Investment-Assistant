"""NED-06 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are N
(number of dividends), D1 and D2 (the dividends) and I (other income).
T is the sum of the dividends, Y = I + T is the total income and A is the
Personal Allowance. Rounding is ignored.

Symbolic tree (yes branch first):

N < 1
|-- yes: P1 ValueError
`-- no: N > 50
    |-- yes: P2 ValueError
    `-- no: I < 0
        |-- yes: P3 ValueError
        `-- no: pass 1, D1 < 0
            |-- yes: P4 ValueError
            `-- no: another dividend
                |-- no: T = D1, income tree, P5 to P19
                `-- yes: pass 2, D2 < 0
                    |-- yes: P20 ValueError
                    `-- no: T = D1 + D2, income tree, P21 to P35

Income tree:

Y > 125140
|-- yes: A = 0. I < A is false, as I >= 0
`-- no: Y > 100000
    |-- yes: A = 12570 - (Y - 100000) / 2, then I < A
    `-- no: A = 12570, then I < A

The bands loop then runs 3 times. On each pass the decision is whether any
dividend is left for that band. S = max(0, I - A) is the taxable income
below the dividends. L is what is left after the allowances:
L = T - max(0, A - I) - 500, or 0 if that is negative.

Taxed bands         Path condition
none                L = 0
10.75%              L > 0 and S + 500 + L <= 37700
10.75% and 35.75%   S + 500 < 37700 < S + 500 + L <= 125140
35.75%              S + 500 >= 37700 and S + 500 + L <= 125140, L > 0
35.75% and 39.35%   37700 <= S + 500 < 125140 < S + 500 + L
39.35%              S + 500 >= 125140 and L > 0
all three           S + 500 < 37700 and S + 500 + L > 125140

Income tree leaf        none  10.75  both lower  35.75  both upper  39.35  all
Y <= 100000, I < A      P5    P6     P7          -      -           -      -
Y <= 100000, I >= A     P8    P9     P11         P10    -           -      -
Y <= 125140, I < A      -     -      P12         -      -           -      -
Y <= 125140, I >= A     P13   -      P15         P14    -           -      -
Y > 125140              P16   -      -           -      P18         P17    P19

A dash is infeasible. For example, no dividend reaches the 39.35% band when
Y <= 125140, and when Y > 125140 any tax includes that band. With two
dividends the same table gives P21 to P35, 16 higher than the numbers
above. The payments loop is limited to 2 passes. That gives 35 feasible
paths. The solution to each path condition is in the lists below.
"""

import unittest

from investment_assistant.calculators import estimate_dividend_tax

# Path, dividends, other income, start of the error message.
ERROR_PATHS = [
    ("P1", [], 0, "Enter from 1"),
    ("P2", [100] * 51, 0, "Enter from 1"),
    ("P3", [100], -1, "Other income"),
    ("P4", [-1], 0, "Dividends cannot"),
    ("P20", [100, -1], 0, "Dividends cannot"),
]

# Path number, total dividends, other income, rates that apply, tax.
VALID_PATHS = [
    (5, 2000, 10000, [], 0),
    (6, 4500, 10570, [10.75], 215),
    (7, 60000, 570, [10.75, 35.75], 7681.25),
    (8, 500, 20000, [], 0),
    (9, 3000, 29570, [10.75], 268.75),
    (10, 2500, 60570, [35.75], 715),
    (11, 2500, 49270, [10.75, 35.75], 590),
    (12, 110020, 0, [10.75, 35.75], 27150.7),
    (13, 500, 109500, [], 0),
    (14, 2500, 108000, [35.75], 715),
    (15, 67260, 42760, [10.75, 35.75], 23366.7),
    (16, 500, 130000, [], 0),
    (17, 2500, 130000, [39.35], 787),
    (18, 5000, 122640, [35.75, 39.35], 1698.75),
    (19, 100000, 35200, [10.75, 35.75, 39.35], 35433.41),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path in the symbolic tree."""

    def assert_path(self, dividends, income, rates, tax):
        """Check the bands that are taxed and the tax."""
        result = estimate_dividend_tax(dividends, income)
        self.assertEqual(rates, [band[0] for band in result["taxed"]])
        self.assertEqual(tax, result["tax"])

    def test_paths_that_end_in_errors(self):
        """Expected: ValueError with the message listed above."""
        for path, dividends, income, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    estimate_dividend_tax(dividends, income)

    def test_paths_with_one_dividend(self):
        """P5 to P19. Expected: the rates and tax listed above."""
        for path, total, income, rates, tax in VALID_PATHS:
            with self.subTest(path=path):
                self.assert_path([total], income, rates, tax)

    def test_paths_with_two_dividends(self):
        """P21 to P35. The same total in two payments."""
        for path, total, income, rates, tax in VALID_PATHS:
            with self.subTest(path=path + 16):
                self.assert_path([total - 100, 100], income, rates, tax)


if __name__ == "__main__":
    unittest.main()
