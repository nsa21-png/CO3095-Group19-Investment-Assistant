"""White-box tests: branch coverage.

Tool: unittest, with coverage.py (--branch) to measure. Function under
test: add_holding (user story #11). Every decision is made true and false
at least once, so every branch is taken.

Decision                                       True    False
D1  portfolio is None                          A1      A13
D2  symbol is not text                         A2      A13
D3  symbol does not fit the pattern            A3      A13
D4  asset type is not known                    A4      A13
D5  crypto in an ISA, SIPP or JISA             A5      A13
D6  quantity is not above 0                    A6      A13
D7  a bond with a fractional quantity          A7      A13
D8  price is not above 0                       A8      A13
D9  currency is not supported                  A9      A13
D10 currency differs from the portfolio's      A10     A13
D11 (foreign) rate is not above 0              A10     A14
D12 symbol is not held yet                     A13     A15
D13 (new) 50 holdings already                  A11     A13
D14 (held) asset type differs                  A12     A15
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


class TestBranches(unittest.TestCase):
    """One test for each numbered case."""

    def test_a1_no_portfolio(self):
        """D1 true."""
        self.assertEqual(
            ("NO_PORTFOLIO", None),
            add_holding(None, "VUSA", "etf", 1, 10.0))

    def test_a2_symbol_not_text(self):
        """D1 false, D2 true."""
        self.assertEqual(
            ("SYMBOL_NOT_TEXT", None),
            add_holding(make_portfolio(), 5, "etf", 1, 10.0))

    def test_a3_symbol_invalid(self):
        """D2 false, D3 true."""
        self.assertEqual(
            ("SYMBOL_INVALID", None),
            add_holding(make_portfolio(), "A B", "etf", 1, 10.0))

    def test_a4_asset_type_unknown(self):
        """D3 false, D4 true."""
        self.assertEqual(
            ("ASSET_TYPE_INVALID", None),
            add_holding(make_portfolio(), "VUSA", "gold", 1, 10.0))

    def test_a5_crypto_in_a_wrapper_account(self):
        """D4 false, D5 true."""
        self.assertEqual(
            ("CRYPTO_NOT_ALLOWED", None),
            add_holding(make_portfolio("SIPP"), "BTC", "crypto", 1, 10.0))

    def test_a6_quantity_invalid(self):
        """D5 false, D6 true."""
        self.assertEqual(
            ("QUANTITY_INVALID", None),
            add_holding(make_portfolio(), "VUSA", "etf", 0, 10.0))

    def test_a7_fraction_of_a_bond(self):
        """D6 false, D7 true."""
        self.assertEqual(
            ("BOND_WHOLE_UNITS", None),
            add_holding(make_portfolio(), "GILT", "bond", 1.5, 10.0))

    def test_a8_price_invalid(self):
        """D7 false, D8 true."""
        self.assertEqual(
            ("PRICE_INVALID", None),
            add_holding(make_portfolio(), "VUSA", "etf", 1, -1))

    def test_a9_currency_unsupported(self):
        """D8 false, D9 true."""
        self.assertEqual(
            ("CURRENCY_UNSUPPORTED", None),
            add_holding(
                make_portfolio(), "VUSA", "etf", 1, 10.0, "CHF", 1.1))

    def test_a10_foreign_currency_without_a_rate(self):
        """D9 false, D10 true, D11 true."""
        self.assertEqual(
            ("FX_RATE_MISSING", None),
            add_holding(make_portfolio(), "VUSA", "etf", 1, 10.0, "EUR"))

    def test_a11_holding_limit(self):
        """D12 true, D13 true."""
        self.assertEqual(
            ("HOLDING_LIMIT", None),
            add_holding(make_portfolio(held=50), "NEW", "etf", 1, 10.0))

    def test_a12_asset_type_conflict(self):
        """D12 false, D14 true."""
        portfolio = make_portfolio(held=1)
        self.assertEqual(
            ("ASSET_TYPE_CONFLICT", None),
            add_holding(portfolio, "S0", "etf", 1, 10.0))

    def test_a13_new_holding_in_the_portfolio_currency(self):
        """D1 to D9 false, D10 false, D12 true, D13 false."""
        portfolio = make_portfolio()
        code, holding = add_holding(portfolio, "VUSA", "etf", 4, 25.0)
        self.assertEqual(("OK", 4, 25.0),
                         (code, holding.quantity, holding.average_cost))

    def test_a14_new_holding_in_a_foreign_currency(self):
        """D10 true, D11 false."""
        _, holding = add_holding(
            make_portfolio(), "VUSA", "etf", 4, 25.0, "USD", 0.8)
        self.assertAlmostEqual(20.0, holding.average_cost)

    def test_a15_merge_into_an_existing_holding(self):
        """D12 false, D14 false."""
        portfolio = make_portfolio(held=1)
        code, holding = add_holding(portfolio, "S0", "stock", 3, 5.0)
        self.assertEqual(("OK", 4, 4.0),
                         (code, holding.quantity, holding.average_cost))


if __name__ == "__main__":
    unittest.main()
