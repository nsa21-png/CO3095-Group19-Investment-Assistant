"""White-box testing, technique: statement coverage.

Tool: unittest, with coverage.py to measure. Function under test: add_holding
(user story #11). There is one test for each return statement, so every
statement in the function runs at least once.
"""

import unittest

from investment_assistant.portfolio import Portfolio, add_holding


def new_portfolio(account_type="GIA", currency="GBP"):
    return Portfolio("Main", account_type, currency)


class AddHoldingStatements(unittest.TestCase):
    def test_no_portfolio(self):
        self.assertEqual(
            add_holding(None, "VUSA", "etf", 1, 1.0), ("NO_PORTFOLIO", None)
        )

    def test_symbol_not_text(self):
        self.assertEqual(
            add_holding(new_portfolio(), 5, "etf", 1, 1.0),
            ("SYMBOL_NOT_TEXT", None),
        )

    def test_symbol_invalid(self):
        self.assertEqual(
            add_holding(new_portfolio(), "bad symbol!", "etf", 1, 1.0),
            ("SYMBOL_INVALID", None),
        )

    def test_asset_type_invalid(self):
        self.assertEqual(
            add_holding(new_portfolio(), "VUSA", "gold", 1, 1.0),
            ("ASSET_TYPE_INVALID", None),
        )

    def test_crypto_not_allowed_in_a_tax_wrapper(self):
        self.assertEqual(
            add_holding(new_portfolio("ISA"), "BTC", "crypto", 1, 1.0),
            ("CRYPTO_NOT_ALLOWED", None),
        )

    def test_quantity_invalid(self):
        self.assertEqual(
            add_holding(new_portfolio(), "VUSA", "etf", "ten", 1.0),
            ("QUANTITY_INVALID", None),
        )

    def test_bond_in_part_units(self):
        self.assertEqual(
            add_holding(new_portfolio(), "GILT", "bond", 2.5, 1.0),
            ("BOND_WHOLE_UNITS", None),
        )

    def test_price_invalid(self):
        self.assertEqual(
            add_holding(new_portfolio(), "VUSA", "etf", 1, 0),
            ("PRICE_INVALID", None),
        )

    def test_currency_unsupported(self):
        self.assertEqual(
            add_holding(new_portfolio(), "VUSA", "etf", 1, 1.0, "JPY"),
            ("CURRENCY_UNSUPPORTED", None),
        )

    def test_foreign_currency_without_a_rate(self):
        self.assertEqual(
            add_holding(new_portfolio(), "AAPL", "stock", 1, 100, "USD"),
            ("FX_RATE_MISSING", None),
        )

    def test_holding_limit(self):
        portfolio = new_portfolio()
        for index in range(50):
            add_holding(portfolio, "S" + str(index), "stock", 1, 1.0)
        self.assertEqual(
            add_holding(portfolio, "NEW", "stock", 1, 1.0),
            ("HOLDING_LIMIT", None),
        )

    def test_new_holding_is_stored_with_a_cleaned_symbol(self):
        portfolio = new_portfolio()
        code, holding = add_holding(portfolio, " vusa ", "etf", 10, 50.0)
        self.assertEqual(code, "OK")
        self.assertIs(portfolio.holdings["VUSA"], holding)
        self.assertEqual(
            (holding.symbol, holding.quantity, holding.average_cost),
            ("VUSA", 10, 50.0),
        )

    def test_asset_type_conflict(self):
        portfolio = new_portfolio()
        add_holding(portfolio, "VUSA", "etf", 1, 1.0)
        self.assertEqual(
            add_holding(portfolio, "VUSA", "fund", 1, 1.0),
            ("ASSET_TYPE_CONFLICT", None),
        )

    def test_more_of_a_symbol_merges_at_the_average_cost(self):
        portfolio = new_portfolio()
        add_holding(portfolio, "VUSA", "etf", 10, 2.0)
        code, holding = add_holding(portfolio, "VUSA", "etf", 10, 4.0)
        self.assertEqual(code, "OK")
        self.assertEqual(len(portfolio.holdings), 1)
        self.assertEqual(holding.quantity, 20)
        self.assertAlmostEqual(holding.average_cost, 3.0)


if __name__ == "__main__":
    unittest.main()
