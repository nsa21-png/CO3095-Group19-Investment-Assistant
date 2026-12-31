"""NED-04 research tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. The last
constraint that has not been tried is then negated and solved to reach a
new path. The symbols are the same as in the symbolic execution tests.

Start: B = 10000, T = 0 and two platforms with P = 0.5 and no cap, where
the second one also has F = 10. The path condition of the starting input is
c1 B > 0, c2 T >= 0, c3 N >= 2, c4 N <= 10, then for each platform its fees
are not negative, P <= 10 and M = 0, and last the loop ends and the costs
differ. "(M=0) and (M=80)" gives the settings of platforms 1 and 2. P is
0.5 unless it is given.

Run  Negated constraint                   Change to the input
1    none, starting input                 none
2    costs differ of run 1: C1 = C2       platform 2 has F = 0
3    the loop ends of run 2: a third pass add a third platform, 60 flat
4    M2 = 0 of run 3: M2 > 0              (M=0) and (M=80)
5    costs differ of run 4: C1 = C2       platform 2 has F = 0
6    H2 <= M2 of run 5: H2 > M2           (M=0) and (P=1, M=50)
7    costs differ of run 6: C1 = C2       platform 2 has F = 0
8    P2 <= 10 of run 7: P2 > 10           (M=0) and (P=11)
9    fees 2 >= 0 of run 8: F2 < 0         (M=0) and (F=-1)
10   M1 = 0 of run 9: M1 > 0              (M=80) and (M=0)
11   costs differ of run 10: C1 = C2      platform 2 has F = 0
12   M2 = 0 of run 11: M2 > 0             (M=80) and (M=80)
13   costs differ of run 12: C1 = C2      platform 2 has F = 0
14   H2 <= M2 of run 13: H2 > M2          (M=80) and (P=1, M=50)
15   costs differ of run 14: C1 = C2      platform 2 has F = 0
16   P2 <= 10 of run 15: P2 > 10          (M=80) and (P=11)
17   fees 2 >= 0 of run 16: F2 < 0        (M=80) and (F=-1)
18   H1 <= M1 of run 17: H1 > M1          (P=1, M=50) and (M=0)
19   costs differ of run 18: C1 = C2      platform 2 has F = 0
20   M2 = 0 of run 19: M2 > 0             (P=1, M=50) and (M=80)
21   costs differ of run 20: C1 = C2      platform 2 has F = 0
22   H2 <= M2 of run 21: H2 > M2          (P=1, M=50) and (P=1, M=50)
23   costs differ of run 22: C1 = C2      platform 2 has F = 0
24   P2 <= 10 of run 23: P2 > 10          (P=1, M=50) and (P=11)
25   fees 2 >= 0 of run 24: F2 < 0        (P=1, M=50) and (F=-1)
26   P1 <= 10 of run 25: P1 > 10          platform 1 P = 11
27   fees 1 >= 0 of run 26: F1 < 0        platform 1 F = -1
28   N <= 10 of run 27: N > 10            12 platforms
29   N >= 2 of run 27: N < 2              no platforms
30   T >= 0 of run 27: T < 0              T = -1
31   B > 0 of run 27: B <= 0              B = 0

After run 31 every constraint has been negated within the limit of 2
passes, so the search stops. It reaches the same 31 paths as symbolic
execution.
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


# Run, platform 1, platform 2, extra flat fee on platform 2, outcome.
VALID_RUNS = [
    (1, NO_CAP, NO_CAP, 10, "one cheapest"),
    (2, NO_CAP, NO_CAP, 0, "same cost"),
    (4, NO_CAP, UNDER_CAP, 10, "one cheapest"),
    (5, NO_CAP, UNDER_CAP, 0, "same cost"),
    (6, NO_CAP, CAPPED, 10, "one cheapest"),
    (7, NO_CAP, CAPPED, 0, "same cost"),
    (10, UNDER_CAP, NO_CAP, 10, "one cheapest"),
    (11, UNDER_CAP, NO_CAP, 0, "same cost"),
    (12, UNDER_CAP, UNDER_CAP, 10, "one cheapest"),
    (13, UNDER_CAP, UNDER_CAP, 0, "same cost"),
    (14, UNDER_CAP, CAPPED, 10, "one cheapest"),
    (15, UNDER_CAP, CAPPED, 0, "same cost"),
    (18, CAPPED, NO_CAP, 10, "one cheapest"),
    (19, CAPPED, NO_CAP, 0, "same cost"),
    (20, CAPPED, UNDER_CAP, 10, "one cheapest"),
    (21, CAPPED, UNDER_CAP, 0, "same cost"),
    (22, CAPPED, CAPPED, 10, "one cheapest"),
    (23, CAPPED, CAPPED, 0, "same cost"),
]

# Run, (B, T, platforms), start of the error message.
ERROR_RUNS = [
    (8, (10000, 0, platforms_for(NO_CAP, ABOVE_10)), "Percentage"),
    (9, (10000, 0, platforms_for(NO_CAP, NEGATIVE)), "Platform fees"),
    (16, (10000, 0, platforms_for(UNDER_CAP, ABOVE_10)), "Percentage"),
    (17, (10000, 0, platforms_for(UNDER_CAP, NEGATIVE)), "Platform fees"),
    (24, (10000, 0, platforms_for(CAPPED, ABOVE_10)), "Percentage"),
    (25, (10000, 0, platforms_for(CAPPED, NEGATIVE)), "Platform fees"),
    (26, (10000, 0, platforms_for(ABOVE_10, NO_CAP)), "Percentage"),
    (27, (10000, 0, platforms_for(NEGATIVE, NO_CAP)), "Platform fees"),
    (28, (10000, 0, platforms_for(NO_CAP, NO_CAP) * 6), "Compare"),
    (29, (10000, 0, []), "Compare"),
    (30, (10000, -1, platforms_for(NO_CAP, NO_CAP)), "Trades"),
    (31, (0, 0, platforms_for(NO_CAP, NO_CAP)), "Balance"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_that_return_a_result(self):
        """Expected: a cost of 50, the outcome above and the extra saved."""
        for number, first, second, extra, outcome in VALID_RUNS:
            with self.subTest(run=number):
                result = compare_platform_costs(
                    10000, 0, platforms_for(first, second, extra))
                self.assertEqual(("First", 50), result["costs"][0])
                self.assertEqual(outcome, result["outcome"])
                self.assertEqual(extra, result["saving"])

    def test_run_3_makes_a_third_pass(self):
        """Expected: joint cheapest, saving 10."""
        platforms = platforms_for(NO_CAP, NO_CAP) + [("Third", 0, 60, 0, 0)]
        result = compare_platform_costs(10000, 0, platforms)
        self.assertEqual("joint cheapest", result["outcome"])
        self.assertEqual(10, result["saving"])

    def test_runs_that_raise_an_error(self):
        """Expected: ValueError with the message listed above."""
        for number, inputs, message in ERROR_RUNS:
            with self.subTest(run=number):
                with self.assertRaisesRegex(ValueError, message):
                    compare_platform_costs(*inputs)


if __name__ == "__main__":
    unittest.main()
