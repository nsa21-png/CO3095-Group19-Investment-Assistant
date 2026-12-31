"""NED-04 research tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
B (balance), T (trades) and N (number of platforms). Each platform has P
(percentage fee), F (flat fee), D (cost of a trade) and M (fee cap).
H = B x P / 100 is the percentage fee in pounds and C is the yearly cost.
The number after a symbol says which platform it belongs to.

Symbolic tree (yes branch first):

B <= 0
|-- yes: P1 ValueError
`-- no: T < 0
    |-- yes: P2 ValueError
    `-- no: N < 2
        |-- yes: P3 ValueError
        `-- no: N > 10
            |-- yes: P4 ValueError
            `-- no: pass 1, smallest of P1, F1, D1, M1 < 0
                |-- yes: P5 ValueError
                `-- no: P1 > 10
                    |-- yes: P6 ValueError
                    `-- no: M1 > 0
                        |-- no: "no cap", go to pass 2
                        `-- yes: H1 > M1
                            |-- no: "under cap", go to pass 2
                            `-- yes: "capped", go to pass 2

Pass 2, drawn once for each of the three ways out of pass 1:

smallest of P2, F2, D2, M2 < 0
|-- yes: ValueError              P7 no cap, P9 under cap, P11 capped
`-- no: P2 > 10
    |-- yes: ValueError          P8 no cap, P10 under cap, P12 capped
    `-- no: M2 > 0, then H2 > M2, giving the same three ways as pass 1
        `-- each way: dearest C - cheapest C = 0
            |-- yes: same cost       P14, P16 and so on, up to P30
            `-- no: one cheapest     P13, P15 and so on, up to P29

The loop is limited to 2 passes, which is the smallest number allowed.
With 2 platforms, "joint cheapest" is infeasible: if the two lowest costs
are equal, the saving is 0. P31 uses a third pass to reach it. The solution
to each path condition is in the lists below, with B = 10000 and T = 0.
"""

import unittest

from investment_assistant.calculators import compare_platform_costs


# One way through the fee cap decisions, as (P, F, D, M). Each costs 50.
NO_CAP = (0.5, 0, 0, 0)
UNDER_CAP = (0.5, 0, 0, 80)
CAPPED = (1, 0, 0, 50)
NEGATIVE = (0.5, -1, 0, 0)
ABOVE_10 = (11, 0, 0, 0)


def platforms_for(first, second, extra=0):
    """Return two platforms. extra is added to the second flat fee."""
    percent, flat, trade, cap = second
    return [("First",) + first,
            ("Second", percent, flat + extra, trade, cap)]


# Path, solution (B, T, platforms), start of the error message.
ERROR_PATHS = [
    ("P1", (0, 0, platforms_for(NO_CAP, NO_CAP)), "Balance"),
    ("P2", (10000, -1, platforms_for(NO_CAP, NO_CAP)), "Trades"),
    ("P3", (10000, 0, []), "Compare"),
    ("P4", (10000, 0, platforms_for(NO_CAP, NO_CAP) * 6), "Compare"),
    ("P5", (10000, 0, platforms_for(NEGATIVE, NO_CAP)), "Platform fees"),
    ("P6", (10000, 0, platforms_for(ABOVE_10, NO_CAP)), "Percentage"),
    ("P7", (10000, 0, platforms_for(NO_CAP, NEGATIVE)), "Platform fees"),
    ("P8", (10000, 0, platforms_for(NO_CAP, ABOVE_10)), "Percentage"),
    ("P9", (10000, 0, platforms_for(UNDER_CAP, NEGATIVE)), "Platform fees"),
    ("P10", (10000, 0, platforms_for(UNDER_CAP, ABOVE_10)), "Percentage"),
    ("P11", (10000, 0, platforms_for(CAPPED, NEGATIVE)), "Platform fees"),
    ("P12", (10000, 0, platforms_for(CAPPED, ABOVE_10)), "Percentage"),
]

# Path, platform 1, platform 2, extra flat fee on platform 2, outcome.
VALID_PATHS = [
    ("P13", NO_CAP, NO_CAP, 10, "one cheapest"),
    ("P14", NO_CAP, NO_CAP, 0, "same cost"),
    ("P15", NO_CAP, UNDER_CAP, 10, "one cheapest"),
    ("P16", NO_CAP, UNDER_CAP, 0, "same cost"),
    ("P17", NO_CAP, CAPPED, 10, "one cheapest"),
    ("P18", NO_CAP, CAPPED, 0, "same cost"),
    ("P19", UNDER_CAP, NO_CAP, 10, "one cheapest"),
    ("P20", UNDER_CAP, NO_CAP, 0, "same cost"),
    ("P21", UNDER_CAP, UNDER_CAP, 10, "one cheapest"),
    ("P22", UNDER_CAP, UNDER_CAP, 0, "same cost"),
    ("P23", UNDER_CAP, CAPPED, 10, "one cheapest"),
    ("P24", UNDER_CAP, CAPPED, 0, "same cost"),
    ("P25", CAPPED, NO_CAP, 10, "one cheapest"),
    ("P26", CAPPED, NO_CAP, 0, "same cost"),
    ("P27", CAPPED, UNDER_CAP, 10, "one cheapest"),
    ("P28", CAPPED, UNDER_CAP, 0, "same cost"),
    ("P29", CAPPED, CAPPED, 10, "one cheapest"),
    ("P30", CAPPED, CAPPED, 0, "same cost"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each feasible path in the symbolic tree."""

    def test_p1_to_p12_end_in_errors(self):
        """Expected: ValueError with the message listed above."""
        for path, inputs, message in ERROR_PATHS:
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    compare_platform_costs(*inputs)

    def test_p13_to_p30_return_a_result(self):
        """Expected: a cost of 50, the outcome above and the extra saved."""
        for path, first, second, extra, outcome in VALID_PATHS:
            with self.subTest(path=path):
                result = compare_platform_costs(
                    10000, 0, platforms_for(first, second, extra))
                self.assertEqual(("First", 50), result["costs"][0])
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(extra, result["saving"])

    def test_p31_joint_cheapest(self):
        """A third pass with a cost of 60. Expected: joint cheapest."""
        platforms = platforms_for(NO_CAP, NO_CAP) + [("Third", 0, 60, 0, 0)]
        result = compare_platform_costs(10000, 0, platforms)
        self.assertEqual("joint cheapest", result["outcome"])
        self.assertEqual(10, result["saving"])


if __name__ == "__main__":
    unittest.main()
