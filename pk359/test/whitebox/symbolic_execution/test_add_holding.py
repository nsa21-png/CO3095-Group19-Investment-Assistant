"""White-box tests: symbolic execution.

Tool: unittest, with path conditions worked out by hand. The symbols are
P (portfolio), S (symbol), A (asset_type), Q (quantity), U (unit_price),
C (currency) and R (fx_rate). B is the portfolio's base currency, K its
account type and H the number of holdings it has. E is true when the
cleaned symbol is already held. Compound decisions are treated as one
decision here: "crypto in a wrapper" is A = crypto and K is an ISA, SIPP
or JISA, and "bond fraction" is A = bond and Q is not a whole number.
Condition testing covers their parts.

Symbolic tree (yes branch first):

P is None
|-- yes: Path 1 NO_PORTFOLIO
`-- no: S is not text
    |-- yes: Path 2 SYMBOL_NOT_TEXT
    `-- no: S does not fit the pattern
        |-- yes: Path 3 SYMBOL_INVALID
        `-- no: A is not known
            |-- yes: Path 4 ASSET_TYPE_INVALID
            `-- no: crypto in a wrapper
                |-- yes: Path 5 CRYPTO_NOT_ALLOWED
                `-- no: Q is not above 0
                    |-- yes: Path 6 QUANTITY_INVALID
                    `-- no: bond fraction
                        |-- yes: Path 7 BOND_WHOLE_UNITS
                        `-- no: U is not above 0
                            |-- yes: Path 8 PRICE_INVALID
                            `-- no: C is not supported
                                |-- yes: Path 9 CURRENCY_UNSUPPORTED
                                `-- no: C = B
                                    |-- yes: (same currency) E
                                    |   |-- no: H >= 50
                                    |   |   |-- yes: Path 10 HOLDING_LIMIT
                                    |   |   `-- no: Path 11 OK, new holding
                                    |   `-- yes: held type differs
                                    |       |-- yes: Path 12 CONFLICT
                                    |       `-- no: Path 13 OK, merged
                                    `-- no: R is not above 0
                                        |-- yes: Path 14 FX_RATE_MISSING
                                        `-- no: (foreign currency) E
                                            |-- no: H >= 50
                                            |   |-- yes: Path 15 LIMIT
                                            |   `-- no: Path 16 OK, new
                                            `-- yes: held type differs
                                                |-- yes: Path 17 CONFLICT
                                                `-- no: Path 18 OK, merged

The solution to each path condition is in the list below. There is no
infeasible path.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)


def make_portfolio(account, setup):
    """Return a GBP portfolio. "held" has VUSA as a stock, 5 at 30.0."""
    portfolio = Portfolio("Main", account, "GBP")
    if setup == "fifty":
        for i in range(50):
            portfolio.holdings["S" + str(i)] = Holding(
                "S" + str(i), "stock", 1, 1.0)
    elif setup == "held":
        portfolio.holdings["VUSA"] = Holding("VUSA", "stock", 5, 30.0)
    return portfolio


# Path, solution (K, setup, S, A, Q, U, C, R), expected code.
ERROR_PATHS = [
    (2, ("GIA", "empty", 5, "stock", 10, 50.0, "GBP", None),
     "SYMBOL_NOT_TEXT"),
    (3, ("GIA", "empty", "A B", "stock", 10, 50.0, "GBP", None),
     "SYMBOL_INVALID"),
    (4, ("GIA", "empty", "VUSA", "gold", 10, 50.0, "GBP", None),
     "ASSET_TYPE_INVALID"),
    (5, ("ISA", "empty", "BTC", "crypto", 10, 50.0, "GBP", None),
     "CRYPTO_NOT_ALLOWED"),
    (6, ("GIA", "empty", "VUSA", "stock", 0, 50.0, "GBP", None),
     "QUANTITY_INVALID"),
    (7, ("GIA", "empty", "GILT", "bond", 2.5, 50.0, "GBP", None),
     "BOND_WHOLE_UNITS"),
    (8, ("GIA", "empty", "VUSA", "stock", 10, 0, "GBP", None),
     "PRICE_INVALID"),
    (9, ("GIA", "empty", "VUSA", "stock", 10, 50.0, "JPY", 0.005),
     "CURRENCY_UNSUPPORTED"),
    (10, ("GIA", "fifty", "VUSA", "stock", 10, 50.0, "GBP", None),
     "HOLDING_LIMIT"),
    (12, ("GIA", "held", "VUSA", "etf", 10, 50.0, "GBP", None),
     "ASSET_TYPE_CONFLICT"),
    (14, ("GIA", "empty", "VUSA", "stock", 10, 50.0, "USD", 0),
     "FX_RATE_MISSING"),
    (15, ("GIA", "fifty", "VUSA", "stock", 10, 50.0, "USD", 0.8),
     "HOLDING_LIMIT"),
    (17, ("GIA", "held", "VUSA", "etf", 10, 50.0, "USD", 0.8),
     "ASSET_TYPE_CONFLICT"),
]

# Path, solution, expected quantity and average cost.
OK_PATHS = [
    (11, ("GIA", "empty", "VUSA", "stock", 10, 50.0, "GBP", None), 10, 50.0),
    (13, ("GIA", "held", "VUSA", "stock", 10, 50.0, "GBP", None), 15,
     130 / 3),
    (16, ("GIA", "empty", "VUSA", "stock", 10, 50.0, "USD", 0.8), 10, 40.0),
    (18, ("GIA", "held", "VUSA", "stock", 10, 50.0, "USD", 0.8), 15,
     110 / 3),
]


class TestSymbolicExecution(unittest.TestCase):
    """One case for each path in the symbolic tree."""

    def test_path_1_no_portfolio(self):
        """Expected: NO_PORTFOLIO."""
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            add_holding(None, "VUSA", "stock", 10, 50.0))

    def test_paths_that_end_in_an_error(self):
        """Paths 2 to 10, 12, 14, 15 and 17: the error code."""
        for path, solution, code in ERROR_PATHS:
            with self.subTest(path=path):
                portfolio = make_portfolio(*solution[:2])
                count = len(portfolio.holdings)
                result = add_holding(portfolio, *solution[2:])
                self.assertEqual((code, None), result)
                self.assertEqual(count, len(portfolio.holdings))

    def test_paths_that_add_or_merge_a_holding(self):
        """Paths 11, 13, 16 and 18: OK, with the quantity and cost."""
        for path, solution, quantity, cost in OK_PATHS:
            with self.subTest(path=path):
                portfolio = make_portfolio(*solution[:2])
                code, holding = add_holding(portfolio, *solution[2:])
                self.assertEqual("OK", code)
                self.assertAlmostEqual(quantity, holding.quantity)
                self.assertAlmostEqual(cost, holding.average_cost)
                self.assertIs(holding, portfolio.holdings["VUSA"])


if __name__ == "__main__":
    unittest.main()
