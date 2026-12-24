"""White-box tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to reach a new path.

Symbols: N name, A account type, C currency, G age, P number of portfolios
already held, T the trimmed name, D true when T matches an existing name
ignoring letter case.

Start: N = "Main", A = "GIA", C = "GBP", G = 30, no portfolios. The path
condition of the starting input is c1 N is text, c2 T not blank, c3 length
of T <= 30, c4 A known, c5 C supported, c6 G is a whole number, c7 G >= 0,
c8 G <= 120, c9 A is not JISA, c10 G >= 18, c11 P < 10, c12 not D.

Run 1: the starting input. Result OK.
Run 2: negate c12 of run 1 (D). Existing "main". DUPLICATE_NAME.
Run 3: negate c11 of run 1 (P >= 10). 10 existing. PORTFOLIO_LIMIT.
Run 4: negate c10 of run 1 (G < 18). G = 17. UNDER_18.
Run 5: negate c9 of run 1 (A is JISA). A = JISA. JISA_ADULT.
Run 6: negate "G >= 18" of run 5 (G < 18). A = JISA, G = 17. OK.
Run 7: negate "not D" of run 6 (D). As run 6, existing "main".
       DUPLICATE_NAME.
Run 8: negate "P < 10" of run 6 (P >= 10). As run 6, 10 existing.
       PORTFOLIO_LIMIT.
Run 9: negate c8 of run 1 (G > 120). G = 121. AGE_INVALID.
Run 10: negate c7 of run 1 (G < 0). G = -1. AGE_INVALID.
Run 11: negate c6 of run 1 (G not whole). G = 30.5. AGE_INVALID.
Run 12: negate c5 of run 1 (C unsupported). C = JPY.
        CURRENCY_UNSUPPORTED.
Run 13: negate c4 of run 1 (A unknown). A = XYZ. ACCOUNT_TYPE_INVALID.
Run 14: negate c3 of run 1 (T over 30). N = 31 letters. NAME_TOO_LONG.
Run 15: negate c2 of run 1 (T blank). N = spaces. NAME_EMPTY.
Run 16: negate c1 of run 1 (N not text). N = 5. NAME_NOT_TEXT.

After run 16 every constraint has been negated, so the search stops. It
reaches the same 16 paths as symbolic execution.
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(*names, count=0):
    """Return portfolios for the names, plus count named P0, P1 and so on."""
    names = list(names) + ["P" + str(i) for i in range(count)]
    return {name: Portfolio(name, "GIA", "GBP") for name in names}


# Run, existing portfolios, (N, A, C, G), expected code.
RUNS = [
    (1, existing(), ("Main", "GIA", "GBP", 30), "OK"),
    (2, existing("main"), ("Main", "GIA", "GBP", 30), "DUPLICATE_NAME"),
    (3, existing(count=10), ("Main", "GIA", "GBP", 30), "PORTFOLIO_LIMIT"),
    (4, existing(), ("Main", "GIA", "GBP", 17), "UNDER_18"),
    (5, existing(), ("Main", "JISA", "GBP", 30), "JISA_ADULT"),
    (6, existing(), ("Main", "JISA", "GBP", 17), "OK"),
    (7, existing("main"), ("Main", "JISA", "GBP", 17), "DUPLICATE_NAME"),
    (8, existing(count=10), ("Main", "JISA", "GBP", 17), "PORTFOLIO_LIMIT"),
    (9, existing(), ("Main", "GIA", "GBP", 121), "AGE_INVALID"),
    (10, existing(), ("Main", "GIA", "GBP", -1), "AGE_INVALID"),
    (11, existing(), ("Main", "GIA", "GBP", 30.5), "AGE_INVALID"),
    (12, existing(), ("Main", "GIA", "JPY", 30), "CURRENCY_UNSUPPORTED"),
    (13, existing(), ("Main", "XYZ", "GBP", 30), "ACCOUNT_TYPE_INVALID"),
    (14, existing(), ("n" * 31, "GIA", "GBP", 30), "NAME_TOO_LONG"),
    (15, existing(), ("    ", "GIA", "GBP", 30), "NAME_EMPTY"),
    (16, existing(), (5, "GIA", "GBP", 30), "NAME_NOT_TEXT"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_end_in_the_expected_code(self):
        """Runs 1 to 16: the code in the table."""
        for number, portfolios, inputs, code in RUNS:
            with self.subTest(run=number):
                result_code, portfolio = create_portfolio(
                    portfolios, *inputs)
                self.assertEqual(code, result_code)
                if code == "OK":
                    self.assertIs(portfolios[inputs[0]], portfolio)
                else:
                    self.assertIsNone(portfolio)


if __name__ == "__main__":
    unittest.main()
