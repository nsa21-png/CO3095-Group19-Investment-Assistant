"""White-box tests: condition testing.

Tool: unittest. Every single condition in add_holding is made true and
false, including each part of the two combined decisions (crypto in a
wrapper account, and a fractional bond). In the tests the other conditions
are held at values that let the function reach the one being tested.

Condition                                   True case   False case
C1  portfolio is None                       K1          K3
C2  symbol is not text                      K2          K3
C3  symbol does not fit the pattern         K4          K3
C4  asset type is not known                 K5          K3
C5a asset type is crypto                    K6          K3
C5b account is an ISA, SIPP or JISA         K7          K6
    (only tested after C5a is true)
C6  quantity is not above 0                 K8          K3
C7a asset type is a bond                    K9          K3
C7b quantity is not a whole number          K10         K9
    (only tested after C7a is true)
C8  price is not above 0                    K11         K3
C9  currency is not supported               K12         K3
C10 currency differs from the portfolio's   K13         K3
C11 rate is not above 0                     K14         K15
C12 symbol is not held yet                  K3          K17
C13 50 holdings already held                K16         K3
C14 held asset type differs                 K18         K17
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)


def make_portfolio(account="GIA", held=0):
    """Return a GBP portfolio with `held` stocks, S0, S1 and so on."""
    portfolio = Portfolio("Main", account, "GBP")
    for i in range(held):
        portfolio.holdings["S" + str(i)] = Holding(
            "S" + str(i), "stock", 1, 1.0)
    return portfolio


class TestConditions(unittest.TestCase):
    """Each test makes the conditions listed true or false."""

    def code(self, portfolio, *inputs):
        """Return only the code from add_holding."""
        return add_holding(portfolio, *inputs)[0]

    def test_k1_no_portfolio(self):
        """C1 true."""
        self.assertEqual(
            "NO_PORTFOLIO", self.code(None, "VUSA", "etf", 1, 10.0))

    def test_k2_symbol_not_text(self):
        """C1 false, C2 true."""
        self.assertEqual(
            "SYMBOL_NOT_TEXT",
            self.code(make_portfolio(), None, "etf", 1, 10.0))

    def test_k3_everything_false(self):
        """C1 to C11 and C13 false, C12 true: a new holding is created."""
        self.assertEqual(
            "OK", self.code(make_portfolio(), "VUSA", "etf", 1, 10.0))

    def test_k4_symbol_pattern(self):
        """C3 true."""
        self.assertEqual(
            "SYMBOL_INVALID",
            self.code(make_portfolio(), "VU$A", "etf", 1, 10.0))

    def test_k5_asset_type_unknown(self):
        """C4 true."""
        self.assertEqual(
            "ASSET_TYPE_INVALID",
            self.code(make_portfolio(), "VUSA", "art", 1, 10.0))

    def test_k6_crypto_in_a_general_account(self):
        """C5a true, C5b false."""
        self.assertEqual(
            "OK", self.code(make_portfolio("GIA"), "BTC", "crypto", 1, 10.0))

    def test_k7_crypto_in_each_wrapper_account(self):
        """C5a true, C5b true, for an ISA, a SIPP and a JISA."""
        for account in ("ISA", "SIPP", "JISA"):
            with self.subTest(account=account):
                self.assertEqual(
                    "CRYPTO_NOT_ALLOWED",
                    self.code(make_portfolio(account), "BTC", "crypto", 1, 1))

    def test_k8_quantity_not_above_zero(self):
        """C6 true."""
        self.assertEqual(
            "QUANTITY_INVALID",
            self.code(make_portfolio(), "VUSA", "etf", -1, 10.0))

    def test_k9_whole_bond(self):
        """C7a true, C7b false."""
        self.assertEqual(
            "OK", self.code(make_portfolio(), "GILT", "bond", 4, 10.0))

    def test_k10_fractional_bond(self):
        """C7a true, C7b true."""
        self.assertEqual(
            "BOND_WHOLE_UNITS",
            self.code(make_portfolio(), "GILT", "bond", 4.5, 10.0))

    def test_k11_price_not_above_zero(self):
        """C8 true."""
        self.assertEqual(
            "PRICE_INVALID",
            self.code(make_portfolio(), "VUSA", "etf", 1, 0))

    def test_k12_currency_unsupported(self):
        """C9 true."""
        self.assertEqual(
            "CURRENCY_UNSUPPORTED",
            self.code(make_portfolio(), "VUSA", "etf", 1, 10.0, "NOK", 1))

    def test_k13_foreign_currency(self):
        """C10 true (and C11 false, see K15)."""
        self.assertEqual(
            "OK",
            self.code(make_portfolio(), "VUSA", "etf", 1, 10.0, "USD", 0.8))

    def test_k14_rate_missing_or_not_above_zero(self):
        """C10 true, C11 true for None, 0 and a negative rate."""
        for rate in (None, 0, -0.5):
            with self.subTest(rate=rate):
                self.assertEqual(
                    "FX_RATE_MISSING",
                    self.code(
                        make_portfolio(), "VUSA", "etf", 1, 10.0, "EUR", rate))

    def test_k15_rate_above_zero(self):
        """C11 false."""
        portfolio = make_portfolio()
        _, holding = add_holding(portfolio, "VUSA", "etf", 2, 10.0, "EUR", 2)
        self.assertEqual(20.0, holding.average_cost)

    def test_k16_fifty_holdings(self):
        """C13 true."""
        self.assertEqual(
            "HOLDING_LIMIT",
            self.code(make_portfolio(held=50), "NEW", "etf", 1, 10.0))

    def test_k17_symbol_already_held(self):
        """C12 false, C14 false: the holding is merged."""
        self.assertEqual(
            "OK",
            self.code(make_portfolio(held=1), "S0", "stock", 1, 10.0))

    def test_k18_symbol_held_with_another_type(self):
        """C12 false, C14 true."""
        self.assertEqual(
            "ASSET_TYPE_CONFLICT",
            self.code(make_portfolio(held=1), "S0", "fund", 1, 10.0))


if __name__ == "__main__":
    unittest.main()
