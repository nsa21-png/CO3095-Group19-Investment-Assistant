"""White-box tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
N (name), A (account_type), C (base_currency), G (holder_age) and P (the
number of portfolios already held). T is the trimmed name. D is true when
T matches an existing name, ignoring letter case.

Symbolic tree (yes branch first):

N is not text
|-- yes: Path 1 NAME_NOT_TEXT
`-- no: T is blank
    |-- yes: Path 2 NAME_EMPTY
    `-- no: length of T > 30
        |-- yes: Path 3 NAME_TOO_LONG
        `-- no: A not known
            |-- yes: Path 4 ACCOUNT_TYPE_INVALID
            `-- no: C not supported
                |-- yes: Path 5 CURRENCY_UNSUPPORTED
                `-- no: G not a whole number
                    |-- yes: Path 6 AGE_INVALID
                    `-- no: G < 0
                        |-- yes: Path 7 AGE_INVALID
                        `-- no: G > 120
                            |-- yes: Path 8 AGE_INVALID
                            `-- no: A = JISA
                                |-- yes: G >= 18
                                |   |-- yes: Path 9 JISA_ADULT
                                |   `-- no: P >= 10
                                |       |-- yes: Path 10 PORTFOLIO_LIMIT
                                |       `-- no: D
                                |           |-- yes: Path 11 DUPLICATE_NAME
                                |           `-- no: Path 12 OK
                                `-- no: G < 18
                                    |-- yes: Path 13 UNDER_18
                                    `-- no: P >= 10
                                        |-- yes: Path 14 PORTFOLIO_LIMIT
                                        `-- no: D
                                            |-- yes: Path 15 DUPLICATE_NAME
                                            `-- no: Path 16 OK

Paths 12 and 16 end in the same code, but they come through different
branches, so each is a separate path. The loop that builds the set of
names does not decide a branch. The solution to each path condition is in
the list below. There is no infeasible path.
"""

import unittest

from investment_assistant.portfolio import Portfolio, create_portfolio


def existing(count):
    """Return count portfolios, named P0, P1 and so on."""
    return {
        "P" + str(i): Portfolio("P" + str(i), "GIA", "GBP")
        for i in range(count)
    }


def named(name):
    """Return one existing portfolio with the given name."""
    return {name: Portfolio(name, "GIA", "GBP")}


# Path, solution (N, A, C, G), existing portfolios, expected code.
PATHS = [
    (1, (5, "GIA", "GBP", 30), {}, "NAME_NOT_TEXT"),
    (2, ("  ", "GIA", "GBP", 30), {}, "NAME_EMPTY"),
    (3, ("n" * 31, "GIA", "GBP", 30), {}, "NAME_TOO_LONG"),
    (4, ("Main", "XYZ", "GBP", 30), {}, "ACCOUNT_TYPE_INVALID"),
    (5, ("Main", "GIA", "JPY", 30), {}, "CURRENCY_UNSUPPORTED"),
    (6, ("Main", "GIA", "GBP", 30.5), {}, "AGE_INVALID"),
    (7, ("Main", "GIA", "GBP", -1), {}, "AGE_INVALID"),
    (8, ("Main", "GIA", "GBP", 121), {}, "AGE_INVALID"),
    (9, ("Kids", "JISA", "GBP", 18), {}, "JISA_ADULT"),
    (10, ("Kids", "JISA", "GBP", 17), existing(10), "PORTFOLIO_LIMIT"),
    (11, ("Kids", "JISA", "GBP", 17), named("KIDS"), "DUPLICATE_NAME"),
    (12, ("Kids", "JISA", "GBP", 17), {}, "OK"),
    (13, ("Main", "GIA", "GBP", 17), {}, "UNDER_18"),
    (14, ("Main", "GIA", "GBP", 18), existing(10), "PORTFOLIO_LIMIT"),
    (15, ("Main", "GIA", "GBP", 18), named("main"), "DUPLICATE_NAME"),
    (16, ("Main", "GIA", "GBP", 18), {}, "OK"),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic tree."""

    def test_paths_that_end_in_an_error(self):
        """Paths 1 to 11, 13 to 15: the error code, nothing stored."""
        for path, inputs, start, code in PATHS:
            if code == "OK":
                continue
            with self.subTest(path=path):
                portfolios = dict(start)
                result = create_portfolio(portfolios, *inputs)
                self.assertEqual((code, None), result)
                self.assertEqual(start, portfolios)

    def test_paths_that_create_a_portfolio(self):
        """Paths 12 and 16: OK and the portfolio stored under its name."""
        for path, inputs, start, code in PATHS:
            if code != "OK":
                continue
            with self.subTest(path=path):
                portfolios = dict(start)
                result_code, portfolio = create_portfolio(
                    portfolios, *inputs)
                self.assertEqual("OK", result_code)
                self.assertEqual(inputs[1], portfolio.account_type)
                self.assertIs(portfolios[inputs[0]], portfolio)


if __name__ == "__main__":
    unittest.main()
