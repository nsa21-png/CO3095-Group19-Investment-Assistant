"""White-box tests: concolic testing.

Tool: unittest, with constraints negated and solved by hand. The function
is run with real inputs while its path condition is recorded. One
constraint is then negated and solved to reach a new path.

Symbols: P portfolio, S symbol, A asset type, Q quantity, U unit price, C
currency, R rate, B the portfolio's currency (GBP), K its account type, H
the number of holdings, E true when the symbol is already held.

Start: GIA portfolio, no holdings, S = "VUSA", A = "stock", Q = 10,
U = 50.0, C = "GBP", R = None. The path condition of the starting input
is c1 P is not None, c2 S is text, c3 S fits the pattern, c4 A is known,
c5 not (A is crypto and K is a wrapper), c6 Q is above 0, c7 not (A is a
bond and Q is a fraction), c8 U is above 0, c9 C is supported, c10 C = B,
c11 not E, c12 H < 50.

Run 1: the starting input. A new holding. OK.
Run 2: negate c12 of run 1 (H >= 50). 50 holdings. HOLDING_LIMIT.
Run 3: negate c11 of run 1 (E). VUSA held as a stock. OK, merged.
Run 4: negate "type same" of run 3 (type differs). VUSA held as a stock,
       A = etf. ASSET_TYPE_CONFLICT.
Run 5: negate c10 of run 1 (C is not B). C = USD, R = None.
       FX_RATE_MISSING.
Run 6: negate "R is not above 0" of run 5. R = 0.8. OK, new holding.
Run 7: negate "H < 50" of run 6. 50 holdings. HOLDING_LIMIT.
Run 8: negate "not E" of run 6. VUSA held as a stock. OK, merged.
Run 9: negate "type same" of run 8. A = etf, held as a stock.
       ASSET_TYPE_CONFLICT.
Run 10: negate c9 of run 1 (C unsupported). C = JPY. CURRENCY_UNSUPPORTED.
Run 11: negate c8 of run 1 (U not above 0). U = 0. PRICE_INVALID.
Run 12: negate c7 of run 1 (bond fraction). A = bond, Q = 2.5.
        BOND_WHOLE_UNITS.
Run 13: negate c6 of run 1 (Q not above 0). Q = 0. QUANTITY_INVALID.
Run 14: negate c5 of run 1 (crypto in a wrapper). ISA, A = crypto.
        CRYPTO_NOT_ALLOWED.
Run 15: negate c4 of run 1 (A unknown). A = gold. ASSET_TYPE_INVALID.
Run 16: negate c3 of run 1 (S does not fit). S = "A B". SYMBOL_INVALID.
Run 17: negate c2 of run 1 (S not text). S = 5. SYMBOL_NOT_TEXT.
Run 18: negate c1 of run 1 (P is None). NO_PORTFOLIO.

After run 18 every constraint has been negated, so the search stops. It
reaches the same 18 paths as symbolic execution.
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)


def make_portfolio(account="GIA", setup="empty"):
    """Return a GBP portfolio. "held" has VUSA as a stock, 5 at 30.0."""
    portfolio = Portfolio("Main", account, "GBP")
    if setup == "fifty":
        for i in range(50):
            portfolio.holdings["S" + str(i)] = Holding(
                "S" + str(i), "stock", 1, 1.0)
    elif setup == "held":
        portfolio.holdings["VUSA"] = Holding("VUSA", "stock", 5, 30.0)
    return portfolio


# Run, (account, setup), arguments after the portfolio
# (S, A, Q, U, C, R), expected code.
RUNS = [
    (1, ("GIA", "empty"), ("VUSA", "stock", 10, 50.0, "GBP", None), "OK"),
    (2, ("GIA", "fifty"), ("VUSA", "stock", 10, 50.0, "GBP", None),
     "HOLDING_LIMIT"),
    (3, ("GIA", "held"), ("VUSA", "stock", 10, 50.0, "GBP", None), "OK"),
    (4, ("GIA", "held"), ("VUSA", "etf", 10, 50.0, "GBP", None),
     "ASSET_TYPE_CONFLICT"),
    (5, ("GIA", "empty"), ("VUSA", "stock", 10, 50.0, "USD", None),
     "FX_RATE_MISSING"),
    (6, ("GIA", "empty"), ("VUSA", "stock", 10, 50.0, "USD", 0.8), "OK"),
    (7, ("GIA", "fifty"), ("VUSA", "stock", 10, 50.0, "USD", 0.8),
     "HOLDING_LIMIT"),
    (8, ("GIA", "held"), ("VUSA", "stock", 10, 50.0, "USD", 0.8), "OK"),
    (9, ("GIA", "held"), ("VUSA", "etf", 10, 50.0, "USD", 0.8),
     "ASSET_TYPE_CONFLICT"),
    (10, ("GIA", "empty"), ("VUSA", "stock", 10, 50.0, "JPY", 0.005),
     "CURRENCY_UNSUPPORTED"),
    (11, ("GIA", "empty"), ("VUSA", "stock", 10, 0, "GBP", None),
     "PRICE_INVALID"),
    (12, ("GIA", "empty"), ("GILT", "bond", 2.5, 50.0, "GBP", None),
     "BOND_WHOLE_UNITS"),
    (13, ("GIA", "empty"), ("VUSA", "stock", 0, 50.0, "GBP", None),
     "QUANTITY_INVALID"),
    (14, ("ISA", "empty"), ("BTC", "crypto", 10, 50.0, "GBP", None),
     "CRYPTO_NOT_ALLOWED"),
    (15, ("GIA", "empty"), ("VUSA", "gold", 10, 50.0, "GBP", None),
     "ASSET_TYPE_INVALID"),
    (16, ("GIA", "empty"), ("A B", "stock", 10, 50.0, "GBP", None),
     "SYMBOL_INVALID"),
    (17, ("GIA", "empty"), (5, "stock", 10, 50.0, "GBP", None),
     "SYMBOL_NOT_TEXT"),
]


class TestConcolic(unittest.TestCase):
    """Runs each input found by negating a constraint."""

    def test_runs_end_in_the_expected_code(self):
        """Runs 1 to 17: the code in the table."""
        for number, setup, arguments, code in RUNS:
            with self.subTest(run=number):
                portfolio = make_portfolio(*setup)
                result_code, holding = add_holding(portfolio, *arguments)
                self.assertEqual(code, result_code)
                if code == "OK":
                    self.assertIs(holding, portfolio.holdings["VUSA"])
                else:
                    self.assertIsNone(holding)

    def test_run_18_no_portfolio(self):
        """Run 18: no portfolio. Expected: NO_PORTFOLIO."""
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            add_holding(None, "VUSA", "stock", 10, 50.0))


if __name__ == "__main__":
    unittest.main()
