"""Black-box tests: equivalence partitioning.

Tool: unittest. Function under test: add_holding (user story #11). Each
input is split into classes that the specification treats the same way.
There is one test for each class, using one representative value.

Input        Valid classes                    Invalid classes
portfolio    a portfolio                      none
symbol       letters, digits, . or - (1 to    not text; empty; over 12
             12), in any case, with spaces    characters; other characters
asset type   stock, etf, fund, bond, cash,    anything else
             crypto (crypto not in an ISA,
             SIPP or JISA)
quantity     above 0 (bonds: whole numbers)   0 or below; not a number;
                                              a fraction for a bond
unit price   above 0                          0 or below; not a number
currency     the portfolio's own; another     not GBP, USD or EUR; another
             supported one with a rate        supported one with no rate or
             above 0                          a rate of 0 or below
holdings     new symbol (under 50 held);      new symbol with 50 held; same
             same symbol and same type        symbol with a different type
"""

import unittest

from investment_assistant.portfolio import (
    Holding, Portfolio, add_holding)


def make_portfolio(account="GIA", currency="GBP", held=0):
    """Return a portfolio holding `held` shares of different symbols."""
    portfolio = Portfolio("Main", account, currency)
    for i in range(held):
        symbol = "S" + str(i)
        portfolio.holdings[symbol] = Holding(symbol, "stock", 1, 1.0)
    return portfolio


class InvalidClasses(unittest.TestCase):
    """One representative for each invalid class. Nothing changes."""

    def check_error(self, code, portfolio, *arguments):
        """Expect the error code, no holding and no change."""
        before = dict(portfolio.holdings) if portfolio else None
        self.assertEqual((code, None), add_holding(portfolio, *arguments))
        if portfolio:
            self.assertEqual(before, portfolio.holdings)

    def test_no_portfolio(self):
        self.check_error("NO_PORTFOLIO", None, "VUSA", "etf", 1, 10.0)

    def test_symbol_not_text(self):
        self.check_error(
            "SYMBOL_NOT_TEXT", make_portfolio(), 123, "etf", 1, 10.0)

    def test_symbol_empty(self):
        self.check_error(
            "SYMBOL_INVALID", make_portfolio(), "  ", "etf", 1, 10.0)

    def test_symbol_too_long(self):
        self.check_error(
            "SYMBOL_INVALID", make_portfolio(), "A" * 13, "etf", 1, 10.0)

    def test_symbol_with_other_characters(self):
        self.check_error(
            "SYMBOL_INVALID", make_portfolio(), "AB CD", "etf", 1, 10.0)

    def test_unknown_asset_type(self):
        self.check_error(
            "ASSET_TYPE_INVALID", make_portfolio(), "VUSA", "gold", 1, 10.0)

    def test_crypto_in_a_wrapper_account(self):
        self.check_error(
            "CRYPTO_NOT_ALLOWED", make_portfolio("ISA"),
            "BTC", "crypto", 1, 10.0)

    def test_quantity_zero(self):
        self.check_error(
            "QUANTITY_INVALID", make_portfolio(), "VUSA", "etf", 0, 10.0)

    def test_quantity_negative(self):
        self.check_error(
            "QUANTITY_INVALID", make_portfolio(), "VUSA", "etf", -2, 10.0)

    def test_quantity_not_a_number(self):
        self.check_error(
            "QUANTITY_INVALID", make_portfolio(), "VUSA", "etf", "5", 10.0)

    def test_fraction_of_a_bond(self):
        self.check_error(
            "BOND_WHOLE_UNITS", make_portfolio(), "GILT", "bond", 2.5, 99.0)

    def test_price_zero(self):
        self.check_error(
            "PRICE_INVALID", make_portfolio(), "VUSA", "etf", 1, 0)

    def test_price_not_a_number(self):
        self.check_error(
            "PRICE_INVALID", make_portfolio(), "VUSA", "etf", 1, None)

    def test_currency_unsupported(self):
        self.check_error(
            "CURRENCY_UNSUPPORTED", make_portfolio(), "VUSA", "etf", 1, 10.0,
            "JPY", 0.005)

    def test_foreign_currency_without_a_rate(self):
        self.check_error(
            "FX_RATE_MISSING", make_portfolio(), "VUSA", "etf", 1, 10.0,
            "USD")

    def test_foreign_currency_with_a_rate_of_zero(self):
        self.check_error(
            "FX_RATE_MISSING", make_portfolio(), "VUSA", "etf", 1, 10.0,
            "USD", 0)

    def test_fifty_holdings_already_held(self):
        self.check_error(
            "HOLDING_LIMIT", make_portfolio(held=50), "NEW", "etf", 1, 10.0)

    def test_same_symbol_with_a_different_type(self):
        portfolio = make_portfolio(held=1)
        self.check_error("ASSET_TYPE_CONFLICT", portfolio, "S0", "etf", 1, 1.0)


class ValidClasses(unittest.TestCase):
    """One representative for each valid class."""

    def test_new_holding_in_the_portfolio_currency(self):
        portfolio = make_portfolio()
        code, holding = add_holding(portfolio, "VUSA", "etf", 10, 50.0)
        self.assertEqual("OK", code)
        self.assertEqual(
            ("VUSA", "etf", 10, 50.0),
            (holding.symbol, holding.asset_type, holding.quantity,
             holding.average_cost))
        self.assertIs(holding, portfolio.holdings["VUSA"])

    def test_symbol_is_trimmed_and_upper_cased(self):
        portfolio = make_portfolio()
        code, holding = add_holding(portfolio, "  vusa ", "etf", 1, 50.0)
        self.assertEqual(("OK", "VUSA"), (code, holding.symbol))
        self.assertIn("VUSA", portfolio.holdings)

    def test_each_asset_type_is_accepted(self):
        for asset_type in ("stock", "etf", "fund", "bond", "cash", "crypto"):
            with self.subTest(asset_type=asset_type):
                portfolio = make_portfolio()
                code, _ = add_holding(portfolio, "AAA", asset_type, 2, 5.0)
                self.assertEqual("OK", code)

    def test_crypto_in_a_general_account(self):
        code, _ = add_holding(
            make_portfolio("GIA"), "BTC", "crypto", 0.25, 30000.0)
        self.assertEqual("OK", code)

    def test_fraction_of_a_share(self):
        code, holding = add_holding(make_portfolio(), "VUSA", "etf", 0.5, 80)
        self.assertEqual(("OK", 0.5), (code, holding.quantity))

    def test_whole_bonds(self):
        code, holding = add_holding(make_portfolio(), "GILT", "bond", 3, 99.0)
        self.assertEqual(("OK", 3), (code, holding.quantity))

    def test_foreign_currency_with_a_rate(self):
        code, holding = add_holding(
            make_portfolio(), "AAPL", "stock", 2, 100.0, "USD", 0.8)
        self.assertEqual("OK", code)
        self.assertAlmostEqual(80.0, holding.average_cost)

    def test_same_symbol_and_type_merges_at_the_average_cost(self):
        portfolio = make_portfolio()
        add_holding(portfolio, "VUSA", "etf", 10, 50.0)
        code, holding = add_holding(portfolio, "VUSA", "etf", 10, 70.0)
        self.assertEqual("OK", code)
        self.assertEqual(20, holding.quantity)
        self.assertAlmostEqual(60.0, holding.average_cost)
        self.assertEqual(1, len(portfolio.holdings))

    def test_new_symbol_when_49_are_held(self):
        portfolio = make_portfolio(held=49)
        code, _ = add_holding(portfolio, "NEW", "etf", 1, 10.0)
        self.assertEqual("OK", code)
        self.assertEqual(50, len(portfolio.holdings))


if __name__ == "__main__":
    unittest.main()
